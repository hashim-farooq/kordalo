import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

CUSTOM_FIELDS = {
	"Warehouse": [
		{
			"fieldname": "trader_supplier",
			"label": "Stock Owner (Supplier)",
			"fieldtype": "Link",
			"options": "Supplier",
			"insert_after": "warehouse_type",
			"read_only": 1,
			"search_index": 1,
			"description": "Set by Trader Desk: stock in this warehouse belongs to this supplier.",
		}
	],
	"Employee": [
		{
			"fieldname": "trader_daily_wage",
			"label": "Daily Wage",
			"fieldtype": "Currency",
			"insert_after": "date_of_joining",
			"description": "Used by Trader Desk to pre-fill the daily wage.",
		}
	],
}


def after_install():
	create_custom_fields(CUSTOM_FIELDS, ignore_validate=True)
	frappe.clear_cache(doctype="Warehouse")
	frappe.clear_cache(doctype="Employee")
	show_in_left_column()


def show_in_left_column() -> None:
	"""Put the Trader Desk icon in Kordalo's left column, whatever order the apps were installed in.

	If the Help app already saved the column's arrangement (it does when installed first), add the
	Trader Desk area to it; then hide it from the people who can't open Trader Desk.
	"""
	if "kordalo_help" in frappe.get_installed_apps():
		try:
			from kordalo_help.desk import include_new_areas

			include_new_areas()
		except Exception:
			frappe.log_error(title="Could not add Trader Desk to the left column")
	sync_all_left_columns()


TRADER_DESK_ROLES = {"System Manager", "Accounts User", "Accounts Manager"}


def can_use_trader_desk() -> bool:
	"""Whether the Trader Desk tile belongs on this person's apps screen (same roles as the page)."""
	return bool(TRADER_DESK_ROLES.intersection(frappe.get_roles()))


MODULE = "Trader Desk"
SKIP_USERS = ("Administrator", "Guest")


def sync_left_column(doc, method=None) -> None:
	"""User validate hook: the Trader Desk icon in Kordalo's left column follows the roles.

	The column hides an area through the user's "blocked modules", so people who can't open
	Trader Desk get it blocked, and people who can get it unblocked.
	"""
	if doc.name in SKIP_USERS:
		return
	roles = {row.role for row in doc.get("roles") or []}
	blocked = [row for row in doc.get("block_modules") or [] if row.module == MODULE]
	if TRADER_DESK_ROLES & roles:
		for row in blocked:
			doc.remove(row)
	elif not blocked:
		doc.append("block_modules", {"module": MODULE})


def sync_all_left_columns() -> None:
	"""after_migrate: apply the same rule to every existing user without re-saving them."""
	users = frappe.get_all(
		"User", filters={"user_type": "System User", "name": ["not in", SKIP_USERS]}, pluck="name"
	)
	for user in users:
		roles = set(frappe.get_all("Has Role", filters={"parent": user, "parenttype": "User"}, pluck="role"))
		blocked = frappe.db.exists("Block Module", {"parent": user, "parenttype": "User", "module": MODULE})
		allowed = bool(TRADER_DESK_ROLES & roles)
		if allowed and blocked:
			frappe.db.delete("Block Module", {"parent": user, "parenttype": "User", "module": MODULE})
		elif not allowed and not blocked:
			row = frappe.new_doc(
				"Block Module",
				parent_doc=frappe._dict(name=user, doctype="User"),
				parentfield="block_modules",
			)
			row.update(
				{"parent": user, "parenttype": "User", "parentfield": "block_modules", "module": MODULE}
			)
			row.db_insert()
		else:
			continue
		frappe.clear_cache(user=user)
