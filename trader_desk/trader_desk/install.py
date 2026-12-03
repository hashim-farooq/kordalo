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


TRADER_DESK_ROLES = {"System Manager", "Accounts User", "Accounts Manager"}


def can_use_trader_desk() -> bool:
	"""Whether the Trader Desk tile belongs on this person's apps screen (same roles as the page)."""
	return bool(TRADER_DESK_ROLES.intersection(frappe.get_roles()))
