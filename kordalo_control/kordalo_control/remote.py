"""Functions run ON a client site (``python -m kordalo_control.run_remote <client> <fn> ...``).

They only use Frappe and Kordalo, never the Client Site doctype: kordalo_control is importable on
every site of the bench but installed only on the admin site. Passwords arrive in the
``KORDALO_USER_PASSWORD`` environment variable, never as arguments.
"""

import os

import frappe
from frappe.utils import cint

from kordalo_control.roles import roles_for

PASSWORD_ENV = "KORDALO_USER_PASSWORD"
PROTECTED_USERS = ("Administrator", "Guest")


def _password() -> str | None:
	return os.environ.get(PASSWORD_ENV) or None


def complete_setup(**args) -> dict:
	"""Run the setup wizard non-interactively: language, region, company, chart of accounts."""
	if frappe.is_setup_complete():
		return {"status": "already complete", "companies": frappe.get_all("Company", pluck="name")}

	from frappe.desk.page.setup_wizard.setup_wizard import setup_complete

	frappe.set_user("Administrator")
	setup_complete(
		{
			"language": "English",
			"country": args["country"],
			"timezone": args["timezone"],
			"currency": args["currency"],
			"company_name": args["company_name"],
			"company_abbr": args["company_abbr"],
			"chart_of_accounts": args.get("chart_of_accounts") or "Standard",
			"fy_start_date": args["fy_start_date"],
			"fy_end_date": args["fy_end_date"],
			"setup_demo": 0,
			"enable_telemetry": 0,
		}
	)
	frappe.db.commit()
	if not frappe.is_setup_complete():
		frappe.throw("The setup wizard did not finish; see the Error Log on the client site.")
	return {"status": "ok", "companies": frappe.get_all("Company", pluck="name")}


def upsert_user(email: str, full_name: str, preset: str) -> dict:
	"""Create the user (or update an existing one) with the roles of ``preset``."""
	if email in PROTECTED_USERS:
		frappe.throw(f"{email} cannot be changed from the admin panel.")
	roles = [r for r in roles_for(preset) if frappe.db.exists("Role", r)]
	first_name, _, last_name = (full_name or email).strip().partition(" ")

	frappe.flags.mute_emails = True
	if frappe.db.exists("User", email):
		user = frappe.get_doc("User", email)
		user.set("roles", [])
	else:
		user = frappe.new_doc("User")
		user.email = email
		user.send_welcome_email = 0
	user.update({"first_name": first_name, "last_name": last_name, "enabled": 1, "user_type": "System User"})
	user.append_roles(*roles)
	user.flags.ignore_password_policy = True
	user.save(ignore_permissions=True)

	if password := _password():
		_set_password(email, password)
	if "Sales User" in roles:
		allow_sales_users_to_run_the_till()
		_allow_on_pos_profiles(email)
	frappe.db.commit()
	return {"user": email, "roles": sorted(roles)}


def set_password(email: str) -> dict:
	if email in PROTECTED_USERS or not frappe.db.exists("User", email):
		frappe.throw(f"There is no user {email} on this site.")
	password = _password()
	if not password:
		frappe.throw("No password was given.")
	_set_password(email, password)
	frappe.db.set_value("User", email, "enabled", 1)
	frappe.db.commit()
	return {"user": email}


def set_enabled(email: str, enabled: int) -> dict:
	if email in PROTECTED_USERS or not frappe.db.exists("User", email):
		frappe.throw(f"There is no user {email} on this site.")
	user = frappe.get_doc("User", email)
	user.enabled = cint(enabled)
	user.save(ignore_permissions=True)
	frappe.db.commit()
	return {"user": email, "enabled": user.enabled}


def _set_password(email: str, password: str) -> None:
	from frappe.utils.password import update_password

	update_password(email, password, logout_all_sessions=True)


TILL_DOCTYPES = ("POS Opening Entry", "POS Closing Entry", "Sales Invoice")


def allow_sales_users_to_run_the_till() -> None:
	"""Let cashiers (Sales User) open and close the till and make its sales invoices.

	Kordalo only allows Sales Managers and Accounts Users to do that by default.
	"""
	from frappe.permissions import add_permission, update_permission_property

	rights = {doctype: ("read", "write", "create", "submit") for doctype in TILL_DOCTYPES}
	rights["POS Profile"] = ("read",)
	for doctype, wanted in rights.items():
		perm = frappe.db.get_value(
			"Custom DocPerm",
			{"parent": doctype, "role": "Sales User", "permlevel": 0},
			list(wanted),
			as_dict=True,
		)
		if perm and all(perm.get(right) for right in wanted):
			continue
		add_permission(doctype, "Sales User", 0)
		for right in wanted:
			update_permission_property(doctype, "Sales User", 0, right, 1)
	frappe.clear_cache()


def _allow_on_pos_profiles(email: str) -> None:
	for name in frappe.get_all("POS Profile", filters={"disabled": 0}, pluck="name"):
		profile = frappe.get_doc("POS Profile", name)
		if not any(row.user == email for row in profile.applicable_for_users):
			profile.append("applicable_for_users", {"user": email, "default": 1})
			profile.save(ignore_permissions=True)


def setup_pos(company: str) -> str | None:
	"""A ready-to-use POS Profile for ``company`` (cash payments from its main store)."""
	if existing := frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}):
		return existing
	values = frappe.get_cached_value(
		"Company",
		company,
		[
			"abbr",
			"default_currency",
			"write_off_account",
			"round_off_account",
			"cost_center",
			"default_cash_account",
		],
		as_dict=True,
	)
	warehouse = frappe.db.get_value(
		"Warehouse", {"company": company, "is_group": 0, "warehouse_name": "Stores"}
	) or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0}, order_by="lft asc")
	cash_account = values.default_cash_account or frappe.db.get_value(
		"Account", {"company": company, "account_type": "Cash", "is_group": 0}
	)
	mode = "Cash" if frappe.db.exists("Mode of Payment", "Cash") else None
	if not (warehouse and mode and values.cost_center):
		return None
	if cash_account:
		mode_doc = frappe.get_doc("Mode of Payment", mode)
		if not any(row.company == company for row in mode_doc.accounts):
			mode_doc.append("accounts", {"company": company, "default_account": cash_account})
			mode_doc.save(ignore_permissions=True)

	profile = frappe.new_doc("POS Profile")
	profile.update(
		{
			"__newname": f"{company} POS",
			"company": company,
			"currency": values.default_currency,
			"warehouse": warehouse,
			"write_off_account": values.write_off_account or values.round_off_account,
			"write_off_cost_center": values.cost_center,
			"cost_center": values.cost_center,
			"write_off_limit": 1,
			"selling_price_list": frappe.db.get_single_value("Selling Settings", "selling_price_list")
			or "Standard Selling",
			"update_stock": 1,
			"payments": [{"mode_of_payment": mode, "default": 1}],
		}
	)
	profile.insert(ignore_permissions=True)
	allow_sales_users_to_run_the_till()
	frappe.db.commit()
	return profile.name


def stats() -> dict:
	users = frappe.get_all(
		"User",
		filters={"user_type": "System User", "name": ["not in", PROTECTED_USERS]},
		fields=["name", "full_name", "enabled", "last_active"],
		order_by="last_active desc",
	)
	active = [u.last_active for u in users if u.last_active]
	return {
		"setup_complete": cint(frappe.is_setup_complete()),
		"companies": frappe.get_all("Company", pluck="name", order_by="creation asc"),
		"users": [
			{
				"email": u.name,
				"full_name": u.full_name,
				"enabled": u.enabled,
				"last_active": str(u.last_active or ""),
			}
			for u in users
		],
		"last_active": str(max(active)) if active else None,
		"help_questions": help_questions(),
	}


HELP_QUESTION_DAYS = 35
HELP_QUESTION_LIMIT = 500


def help_questions() -> list[dict]:
	"""Questions the guides don't cover, and answers marked thumbs down, without who asked: the
	admin panel only needs to know which guides are missing. ("Needs someone else" questions are
	about permissions inside the business and stay on the site unless the answer got a thumbs down.)"""
	if not frappe.db.table_exists("Help Question"):
		return []  # the Help app isn't installed on this site
	since = frappe.utils.add_days(frappe.utils.now_datetime(), -HELP_QUESTION_DAYS)
	rows = frappe.get_all(
		"Help Question",
		filters={"creation": [">=", since]},
		or_filters={"outcome": "Not covered", "feedback": "Not helpful"},
		fields=[
			"name",
			"question",
			"outcome",
			"feedback",
			"feedback_note",
			"screen",
			"screen_error",
			"creation",
		],
		order_by="creation desc",
		limit=HELP_QUESTION_LIMIT,
	)
	return [{**row, "creation": str(row.creation)} for row in rows]
