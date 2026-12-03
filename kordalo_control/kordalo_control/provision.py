"""Creating a client site end to end. Runs on the ``provision`` queue, whose only worker (the
``provisioner`` service) has the database root password in ``DB_ROOT_PASSWORD``."""

import os
import re

import frappe
from frappe.utils import add_days, add_years, getdate, now_datetime, nowdate
from frappe.utils.password import remove_encrypted_password

from kordalo_control import bench

QUEUE = "provision"
MONTHS = [
	"January",
	"February",
	"March",
	"April",
	"May",
	"June",
	"July",
	"August",
	"September",
	"October",
	"November",
	"December",
]


def enqueue_provision(name: str) -> None:
	frappe.enqueue(
		"kordalo_control.provision.provision_site",
		queue=QUEUE,
		timeout=3600,
		name=name,
		job_id=f"provision-site::{name}",
		deduplicate=True,
		enqueue_after_commit=True,
	)


ARCHIVE_DIR = ".archived-sites"


def enqueue_delete(name: str) -> None:
	frappe.enqueue(
		"kordalo_control.provision.delete_site",
		queue=QUEUE,
		timeout=3600,
		name=name,
		job_id=f"delete-site::{name}",
		deduplicate=True,
		enqueue_after_commit=True,
	)


def delete_site(name: str) -> None:
	"""Back up and archive a client site, then remove its database. Runs on the provision queue."""
	from kordalo_control import domains

	doc = frappe.get_doc("Client Site", name)
	if doc.status != "Deleting":
		return
	progress = Progress(name)
	progress.step(f"Deleting {doc.domain}: taking a final backup, then archiving the site")
	archive = os.path.join(bench.sites_path(), ARCHIVE_DIR)
	try:
		if bench.site_exists(doc.domain):
			root_password = os.environ.get("DB_ROOT_PASSWORD")
			if not root_password:
				raise bench.BenchError(
					"This worker has no database root password (the provisioner service does)."
				)
			bench.run(
				[
					"drop-site",
					doc.domain,
					"--db-root-username",
					os.environ.get("DB_ROOT_USER") or "root",
					"--db-root-password",
					root_password,
					"--archived-sites-path",
					archive,
				],
				secrets=(root_password,),
				timeout=3000,
			)
	except Exception as error:
		frappe.db.rollback()
		progress.step(f"FAILED: {str(error).strip() or error.__class__.__name__}", status="Suspended")
		frappe.log_error(title=f"Deleting client site {name} failed")
		return
	frappe.db.set_value("Client Site", name, "deleted_on", now_datetime(), update_modified=False)
	progress.step(
		f"Deleted. Final backup and files are in sites/{ARCHIVE_DIR}/{doc.domain}", status="Deleted"
	)
	domains.write_map()


def fiscal_year(start_month: str, today=None) -> tuple[str, str]:
	today = getdate(today or nowdate())
	month = MONTHS.index(start_month) + 1 if start_month in MONTHS else 1
	year = today.year if today.month >= month else today.year - 1
	start = getdate(f"{year}-{month:02d}-01")
	return str(start), str(add_days(add_years(start, 1), -1))


def abbreviation(company_name: str) -> str:
	words = re.findall(r"[A-Za-z0-9]+", company_name)
	abbr = "".join(w[0] for w in words if w.lower() not in ("and", "co", "the", "of"))[:5]
	return (abbr or company_name[:3]).upper()


def timezone_for(country: str) -> str:
	from frappe.geo.country_info import get_country_info

	zones = (get_country_info(country) or {}).get("timezones") or []
	return zones[0] if zones else "Asia/Karachi"


class Progress:
	def __init__(self, name: str):
		self.name = name
		self.lines = (frappe.db.get_value("Client Site", name, "provision_log") or "").splitlines()

	def step(self, message: str, status: str | None = None) -> None:
		self.lines.append(f"{now_datetime():%Y-%m-%d %H:%M:%S}  {message}")
		values = {"provision_log": "\n".join(self.lines[-400:])}
		if status:
			values["status"] = status
		frappe.db.set_value("Client Site", self.name, values, update_modified=False)
		frappe.db.commit()
		frappe.publish_realtime(
			"client_site_progress",
			{"name": self.name, "message": message},
			doctype="Client Site",
			docname=self.name,
		)


def provision_site(name: str) -> None:
	doc = frappe.get_doc("Client Site", name)
	if doc.status not in ("Queued", "Failed"):
		return
	progress = Progress(name)
	progress.step(f"Creating {doc.domain}", status="Creating")
	try:
		_create(doc, progress)
	except Exception as error:
		frappe.db.rollback()
		message = str(error).strip() or error.__class__.__name__
		progress.step(f"FAILED: {message}", status="Failed")
		frappe.log_error(title=f"Creating client site {name} failed")
		return

	remove_encrypted_password("Client Site", name, "owner_password")
	frappe.db.set_value("Client Site", name, "provisioned_on", now_datetime(), update_modified=False)
	progress.step(f"Ready: https://{doc.domain}", status="Active")
	from kordalo_control.api import refresh_site

	refresh_site(name)


def _create(doc, progress: Progress) -> None:
	site = doc.domain
	if not bench.site_exists(site):
		root_password = os.environ.get("DB_ROOT_PASSWORD")
		if not root_password:
			raise bench.BenchError(
				"This worker has no database root password. Client sites are created by the "
				"'provisioner' service; check that it is running."
			)
		admin_password = frappe.generate_hash(length=32)
		apps = ["--install-app", "kordalo", "--install-app", "kordalo_help"] + (
			["--install-app", "trader_desk"] if doc.trader_desk else []
		)
		progress.step("Creating the database and installing Kordalo (a few minutes)")
		bench.run(
			[
				"new-site",
				site,
				"--mariadb-user-host-login-scope=%",
				"--admin-password",
				admin_password,
				"--db-root-username",
				os.environ.get("DB_ROOT_USER") or "root",
				"--db-root-password",
				root_password,
				*apps,
			],
			secrets=(root_password, admin_password),
			timeout=3000,
		)
		scheme = frappe.conf.get("client_url_scheme") or "https"
		bench.run(["--site", site, "set-config", "host_name", f"{scheme}://{site}"])
		bench.run(["--site", site, "enable-scheduler"])
	else:
		progress.step("The site already exists; continuing")

	progress.step(f"Setting up {doc.company_name} ({doc.country}, {doc.currency})")
	fy_start, fy_end = fiscal_year(doc.fy_start_month)
	setup = bench.execute(
		site,
		"complete_setup",
		{
			"company_name": doc.company_name,
			"company_abbr": doc.company_abbr or abbreviation(doc.company_name),
			"country": doc.country,
			"currency": doc.currency,
			"timezone": timezone_for(doc.country),
			"fy_start_date": fy_start,
			"fy_end_date": fy_end,
		},
	)
	companies = (setup or {}).get("companies") or []
	company = doc.company_name if doc.company_name in companies else (companies[0] if companies else None)

	if doc.pos and company:
		profile = bench.execute(site, "setup_pos", {"company": company})
		progress.step(
			f"Point of Sale profile: {profile}" if profile else "Point of Sale: skipped (set it up later)"
		)

	if not any(row.email == doc.owner_email for row in doc.users):
		password = doc.get_password("owner_password", raise_exception=False)
		if not password:
			raise bench.BenchError("The owner's password is no longer stored. Add the owner with 'Add user'.")
		progress.step(f"Creating the owner's login {doc.owner_email}")
		bench.execute(
			site,
			"upsert_user",
			{"email": doc.owner_email, "full_name": doc.owner_full_name, "preset": "Owner"},
			env={"KORDALO_USER_PASSWORD": password},
			secrets=(password,),
		)
		doc.reload()
		doc.append(
			"users",
			{
				"email": doc.owner_email,
				"full_name": doc.owner_full_name,
				"role_preset": "Owner",
				"enabled": 1,
			},
		)
		doc.flags.ignore_validate_update_after_submit = True
		doc.save(ignore_permissions=True)
		frappe.db.commit()
