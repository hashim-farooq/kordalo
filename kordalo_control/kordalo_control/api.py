import ipaddress
import re

import frappe
from frappe import _
from frappe.utils import now_datetime

from kordalo_control import bench
from kordalo_control.kordalo_control.doctype.client_site.client_site import MIN_PASSWORD, base_domain
from kordalo_control.roles import ROLE_PRESETS

PASSWORD_ENV = "KORDALO_USER_PASSWORD"


@frappe.whitelist(allow_guest=True, methods=["GET"])
def tls_allowed(domain: str | None = None) -> str:
	"""Caddy's on-demand TLS "ask" endpoint: 200 only for sites hosted on this server.

	Only answered for requests from inside the server's private network (Caddy calls it directly);
	requests from the internet come through Caddy with their real address and are refused.
	"""
	if not _from_private_network():
		raise frappe.PermissionError
	from kordalo_control import domains

	domain = (domain or "").strip().lower()
	if not (bench.site_exists(domain) or domains.is_mapped(domain)):
		raise frappe.DoesNotExistError
	return "ok"


def _from_private_network() -> bool:
	try:
		address = ipaddress.ip_address(frappe.local.request_ip or "")
	except ValueError:
		return False
	return address.is_private or address.is_loopback


def _site(name: str):
	frappe.only_for("System Manager")
	return frappe.get_doc("Client Site", name)


def _require_active(doc) -> None:
	if doc.status not in ("Active", "Suspended"):
		frappe.throw(_("{0} is not ready yet (status: {1}).").format(doc.domain, doc.status))


def _check_password(password: str | None) -> str:
	if not password or len(password) < MIN_PASSWORD:
		frappe.throw(_("The password must be at least {0} characters.").format(MIN_PASSWORD))
	return password


def _run_remote(doc, method: str, kwargs: dict, password: str | None = None):
	env = {PASSWORD_ENV: password} if password else None
	try:
		return bench.execute(doc.domain, method, kwargs, env=env, secrets=(password,) if password else ())
	except bench.BenchError as error:
		frappe.throw(
			_("{0} said: {1}").format(doc.domain, _last_line(str(error))), title=_("Could not update")
		)


def _last_line(text: str) -> str:
	lines = [line for line in text.splitlines() if line.strip()]
	return lines[-1][:500] if lines else text[:500]


@frappe.whitelist()
def add_user(site: str, email: str, full_name: str, role_preset: str, password: str) -> dict:
	doc = _site(site)
	_require_active(doc)
	email = (email or "").strip().lower()
	frappe.utils.validate_email_address(email, throw=True)
	if role_preset not in ROLE_PRESETS:
		frappe.throw(_("Choose what this user can do."))
	_check_password(password)
	result = _run_remote(
		doc, "upsert_user", {"email": email, "full_name": full_name, "preset": role_preset}, password
	)
	row = next((r for r in doc.users if r.email == email), None) or doc.append("users", {"email": email})
	row.update({"full_name": full_name, "role_preset": role_preset, "enabled": 1})
	doc.save()
	return result


@frappe.whitelist()
def reset_password(site: str, email: str, password: str) -> dict:
	doc = _site(site)
	_require_active(doc)
	_check_password(password)
	return _run_remote(doc, "set_password", {"email": email}, password)


@frappe.whitelist()
def set_user_enabled(site: str, email: str, enabled: int) -> dict:
	doc = _site(site)
	_require_active(doc)
	result = _run_remote(doc, "set_enabled", {"email": email, "enabled": int(enabled)})
	for row in doc.users:
		if row.email == email:
			row.enabled = int(enabled)
	doc.save()
	return result


@frappe.whitelist()
def set_suspended(site: str, suspended: int) -> str:
	doc = _site(site)
	_require_active(doc)
	try:
		bench.run(["--site", doc.domain, "set-maintenance-mode", "on" if int(suspended) else "off"])
	except bench.BenchError as error:
		frappe.throw(_last_line(str(error)))
	doc.db_set("status", "Suspended" if int(suspended) else "Active")
	return doc.status


@frappe.whitelist()
def retry(site: str) -> None:
	doc = _site(site)
	if doc.status != "Failed":
		frappe.throw(_("Only a site whose creation failed can be retried."))
	from kordalo_control.provision import enqueue_provision

	doc.db_set("status", "Queued")
	enqueue_provision(doc.name)


@frappe.whitelist()
def refresh(site: str) -> dict:
	_site(site)
	return refresh_site(site)


def refresh_site(name: str) -> dict:
	"""Pull companies, users and last activity from the client site into its Client Site record."""
	doc = frappe.get_doc("Client Site", name)
	if not bench.site_exists(doc.domain):
		return {}
	stats = bench.execute(doc.domain, "stats") or {}
	users = {u["email"]: u for u in stats.get("users", [])}
	for row in doc.users:
		if remote := users.pop(row.email, None):
			row.enabled = remote["enabled"]
			row.last_active = remote["last_active"] or None
	for email, remote in users.items():
		doc.append(
			"users",
			{
				"email": email,
				"full_name": remote["full_name"],
				"enabled": remote["enabled"],
				"last_active": remote["last_active"] or None,
			},
		)
	companies = stats.get("companies") or []
	doc.companies = "\n".join(companies)
	if companies and not doc.provisioned_on:
		doc.company_name = companies[0]
	doc.users_count = sum(1 for u in stats.get("users", []) if u["enabled"])
	doc.last_active = stats.get("last_active") or None
	doc.stats_updated_on = now_datetime()
	doc.save(ignore_permissions=True)
	store_help_questions(doc.name, stats.get("help_questions") or [])
	return stats


HELP_GAP = "Help Gap"
HELP_GAP_TEXT_FIELDS = ("question", "feedback_note", "screen", "screen_error")
HELP_OUTCOMES = ("Answered", "Not covered", "Needs someone else", "Unavailable")
HELP_FEEDBACK = ("Helpful", "Not helpful")
HELP_GAP_RETENTION_DAYS = 180  # the same as on the client sites


def store_help_questions(site: str, questions: list[dict]) -> int:
	"""Add the client site's unanswered Help questions as Help Gaps, and update the ones already here
	(feedback can come later). The status set in the admin panel (Open/Done/Ignored) is kept."""
	added = 0
	for question in questions if isinstance(questions, list) else []:
		remote_id = str(question.get("name") or "")[:140] if isinstance(question, dict) else ""
		if not remote_id:
			continue
		values = {field: _plain(question.get(field)) for field in HELP_GAP_TEXT_FIELDS}
		outcome, feedback = question.get("outcome"), question.get("feedback")
		values["outcome"] = outcome if outcome in HELP_OUTCOMES else ""
		values["feedback"] = feedback if feedback in HELP_FEEDBACK else ""
		existing = frappe.db.get_value(HELP_GAP, {"client_site": site, "remote_id": remote_id})
		if existing:
			frappe.db.set_value(HELP_GAP, existing, values, update_modified=False)
			continue
		frappe.get_doc(
			{
				"doctype": HELP_GAP,
				"client_site": site,
				"remote_id": remote_id,
				"asked_on": question.get("creation") or None,
				**values,
			}
		).insert(ignore_permissions=True)
		added += 1
	return added


def _plain(value) -> str:
	"""Text from a client site, as plain text: its users typed it, and it is shown here in lists and
	reports (updates bypass Frappe's own cleaning), so no markup may survive."""
	return re.sub(r"[<>\x00-\x08\x0b-\x1f\x7f]", " ", str(value or "")).strip()[:2000]


def delete_old_help_gaps() -> None:
	cutoff = frappe.utils.add_days(now_datetime(), -HELP_GAP_RETENTION_DAYS)
	frappe.db.delete(HELP_GAP, {"creation": ["<", cutoff]})


def refresh_all() -> None:
	from kordalo_control import domains

	for name in frappe.get_all(
		"Client Site", filters={"status": ["in", ["Active", "Suspended"]]}, pluck="name"
	):
		try:
			refresh_site(name)
			doc = frappe.get_doc("Client Site", name)
			if doc.custom_domains:
				domains.refresh(doc)
				doc.save(ignore_permissions=True)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"Refreshing client site {name} failed")


@frappe.whitelist()
def sync_sites() -> list[str]:
	"""Add a Client Site record for every site on this server that does not have one yet."""
	frappe.only_for("System Manager")
	return import_existing_sites()


def import_existing_sites() -> list[str]:
	added = []
	base = base_domain()
	for site in bench.hosted_sites():
		if site == frappe.local.site or frappe.db.exists("Client Site", site):
			continue
		subdomain = site[: -len(base) - 1] if site.endswith("." + base) else site
		doc = frappe.get_doc(
			{
				"doctype": "Client Site",
				"subdomain": subdomain,
				"domain": site,
				"company_name": subdomain.replace("-", " ").title(),
				"status": "Active",
				"trader_desk": 0,
				"pos": 0,
			}
		)
		doc.flags.existing_site = True
		doc.insert(ignore_permissions=True)
		added.append(site)
	return added


@frappe.whitelist()
def role_presets() -> dict:
	from kordalo_control.roles import PRESET_HELP

	return PRESET_HELP


# ---------------------------------------------------------------- custom domains


def _set_host_name(doc, address: str) -> None:
	"""The address the client site uses in links and emails."""
	try:
		bench.run(["--site", doc.domain, "set-config", "host_name", f"https://{address}"])
	except bench.BenchError as error:
		frappe.throw(_last_line(str(error)))


@frappe.whitelist()
def add_domain(site: str, domain: str, is_primary: int = 0) -> dict:
	"""Add the client's own domain. It works as soon as its DNS points at this server."""
	from kordalo_control import domains

	doc = _site(site)
	_require_active(doc)
	domain = domains.validate(domain, doc.name)
	if any(row.domain == domain for row in doc.custom_domains):
		frappe.throw(_("{0} is already added.").format(domain))
	if int(is_primary):
		for row in doc.custom_domains:
			row.is_primary = 0
		_set_host_name(doc, domain)
	doc.append(
		"custom_domains",
		{
			"domain": domain,
			"is_primary": int(is_primary),
			"dns_status": domains.dns_status(domain),
			"checked_on": now_datetime(),
		},
	)
	doc.save()
	domains.write_map()
	return {"domain": domain, "points_here": domains.points_here(domain), "server_ip": domains.server_ip()}


@frappe.whitelist()
def remove_domain(site: str, domain: str) -> None:
	from kordalo_control import domains

	doc = _site(site)
	row = next((r for r in doc.custom_domains if r.domain == domain), None)
	if not row:
		frappe.throw(_("{0} is not one of this site's domains.").format(domain))
	if row.is_primary and bench.site_exists(doc.domain):
		_set_host_name(doc, doc.domain)
	doc.remove(row)
	doc.save()
	domains.write_map()


@frappe.whitelist()
def check_domains(site: str) -> list[dict]:
	from kordalo_control import domains

	doc = _site(site)
	domains.refresh(doc)
	doc.save()
	return [{"domain": r.domain, "dns_status": r.dns_status} for r in doc.custom_domains]


# ---------------------------------------------------------------- deleting a site


@frappe.whitelist()
def delete_site(site: str, confirm: str) -> None:
	"""Delete a suspended client site: a final backup is taken and the site is moved to an archive."""
	doc = _site(site)
	if doc.status != "Suspended":
		frappe.throw(_("Suspend the site first. Only a suspended site can be deleted."))
	if (confirm or "").strip().lower() != doc.domain:
		frappe.throw(_("Type {0} exactly to confirm.").format(doc.domain))
	if doc.domain == frappe.local.site:
		frappe.throw(_("The admin panel cannot delete itself."))
	from kordalo_control.provision import enqueue_delete

	doc.db_set("status", "Deleting")
	enqueue_delete(doc.name)
