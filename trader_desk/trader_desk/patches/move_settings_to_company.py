import frappe

MOVED = (
	"supplier_ownership",
	"walk_in_customer",
	"default_cash_account",
	"default_warehouse",
	"supplier_stock_parent",
)


def execute():
	"""Trader Desk options moved from the site-wide settings to one record per company."""
	values = dict(
		frappe.db.sql(
			"SELECT field, value FROM `tabSingles` WHERE doctype = 'Trader Desk Settings' AND field IN %s",
			((*MOVED, "company"),),
		)
	)
	company = values.get("company")
	if (
		company
		and frappe.db.exists("Company", company)
		and not frappe.db.exists("Trader Desk Company Settings", company)
	):
		doc = frappe.new_doc("Trader Desk Company Settings")
		doc.company = company
		for field in MOVED:
			if values.get(field):
				doc.set(field, values[field])
		doc.flags.ignore_validate = True
		doc.flags.ignore_permissions = True
		doc.insert()
	frappe.db.sql("DELETE FROM `tabSingles` WHERE doctype = 'Trader Desk Settings' AND field IN %s", (MOVED,))
