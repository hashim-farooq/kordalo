"""Whitelisted endpoints behind the Trader Desk page."""

import frappe
from frappe import _
from frappe.utils import cint, getdate

from trader_desk import journal, ledger, opening_stock, reports, trade, workbook_import


def _company(company: str | None) -> str:
	company = ledger.resolve_company(company)
	if not frappe.has_permission("Company", "read", company):
		frappe.throw(_("Not permitted for {0}.").format(company), frappe.PermissionError)
	return company


def _can_read_accounts():
	frappe.has_permission("GL Entry", "read", throw=True)


def _can_read_stock():
	frappe.has_permission("Stock Ledger Entry", "read", throw=True)


@frappe.whitelist()
def get_context(company: str | None = None) -> dict:
	company = _company(company)
	settings = ledger.settings(company)
	return {
		"company": company,
		"currency": ledger.company_value(company, "default_currency"),
		"cash_accounts": ledger.cash_accounts(company),
		"expense_accounts": ledger.expense_accounts(company),
		"settings": {
			"supplier_ownership": cint(settings.supplier_ownership),
			"can_post_stock": cint(frappe.has_permission("Stock Reconciliation", "submit")),
			"average_costing": ledger.company_value(company, "valuation_method") == "Moving Average",
			"walk_in_customer": settings.walk_in_customer,
			"default_cash_account": settings.default_cash_account,
			"default_warehouse": settings.default_warehouse,
			"perpetual_inventory": cint(ledger.company_value(company, "enable_perpetual_inventory")),
		},
		"can_setup": "System Manager" in frappe.get_roles() or "Accounts Manager" in frappe.get_roles(),
	}


@frappe.whitelist()
def item_rates(item_code: str, company: str | None = None) -> dict:
	"""Suggested rates for a line: the selling price, and the average cost as the buying hint."""
	company = _company(company)
	frappe.has_permission("Item", "read", item_code, throw=True)
	selling = frappe.db.get_value(
		"Item Price",
		{"item_code": item_code, "price_list": opening_stock.selling_price_list()},
		"price_list_rate",
	)
	cost = frappe.db.sql(
		"""
		SELECT SUM(b.stock_value) / NULLIF(SUM(b.actual_qty), 0)
		FROM `tabBin` b JOIN `tabWarehouse` w ON w.name = b.warehouse
		WHERE b.item_code = %s AND w.company = %s AND b.actual_qty > 0
		""",
		(item_code, company),
	)[0][0]
	return {"selling": selling or 0, "cost": cost or 0}


@frappe.whitelist(methods=["POST"])
def quick_purchase(
	supplier: str,
	items: str,
	company: str | None = None,
	posting_date: str | None = None,
	post_bill: int = 1,
	paid_from: str | None = None,
) -> dict:
	return trade.quick_purchase(
		_company(company), supplier, items, posting_date, cint(post_bill), paid_from or None
	)


@frappe.whitelist(methods=["POST"])
def quick_sale(
	items: str,
	customer: str | None = None,
	company: str | None = None,
	posting_date: str | None = None,
	post_invoice: int = 1,
	paid_to: str | None = None,
) -> dict:
	return trade.quick_sale(
		_company(company), customer, items, posting_date, cint(post_invoice), paid_to or None
	)


@frappe.whitelist(methods=["POST"])
def record_payment(
	party_type: str,
	party: str,
	amount: float,
	cash_account: str,
	company: str | None = None,
	posting_date: str | None = None,
	memo: str | None = None,
) -> str:
	from trader_desk.payments import make_payment

	return make_payment(_company(company), party_type, party, amount, cash_account, posting_date, memo)


@frappe.whitelist(methods=["POST"])
def add_cash_entry(
	entry_type: str,
	amount: float,
	cash_account: str,
	account: str | None = None,
	company: str | None = None,
	posting_date: str | None = None,
	memo: str | None = None,
) -> str:
	return journal.add_cash_entry(
		_company(company), entry_type, amount, cash_account, account, posting_date, memo
	)


@frappe.whitelist()
def cash_entries(
	company: str | None = None, from_date: str | None = None, to_date: str | None = None
) -> list:
	company = _company(company)
	return frappe.get_list(
		"Trader Cash Entry",
		filters={
			"company": company,
			"posting_date": ["between", [getdate(from_date), getdate(to_date)]],
		},
		fields=[
			"name",
			"posting_date",
			"entry_type",
			"account",
			"amount",
			"cash_account",
			"memo",
			"journal_entry",
		],
		order_by="posting_date desc, creation desc",
		limit=200,
	)


@frappe.whitelist()
def staff(company: str | None = None, posting_date: str | None = None) -> dict:
	company = _company(company)
	employees = frappe.get_list(
		"Employee",
		filters={"company": company, "status": "Active"},
		fields=["name", "employee_name", "trader_daily_wage"],
		order_by="employee_name asc",
		limit=500,
	)
	names = [e.name for e in employees]
	advances = journal.outstanding_advances(names)
	paid = journal.paid_employees(names, posting_date)
	for e in employees:
		e.outstanding = advances.get(e.name, 0)
		e.paid = e.name in paid
	history = frappe.get_list(
		"Trader Wage Payment",
		filters={"company": company},
		fields=["posting_date", "employee_name", "gross", "advance_recovered", "net", "journal_entry"],
		order_by="posting_date desc, creation desc",
		limit=30,
	)
	return {"employees": employees, "history": history}


@frappe.whitelist(methods=["POST"])
def pay_wages(
	rows: str, cash_account: str, company: str | None = None, posting_date: str | None = None
) -> str:
	return journal.pay_wages(_company(company), rows, cash_account, posting_date)


@frappe.whitelist(methods=["POST"])
def save_daily_wages(rows: str) -> int:
	rows = frappe.parse_json(rows) or []
	for row in rows:
		frappe.get_doc("Employee", row["employee"]).check_permission("write")
		frappe.db.set_value("Employee", row["employee"], "trader_daily_wage", row.get("daily_wage") or 0)
	return len(rows)


@frappe.whitelist(methods=["POST"])
def give_advance(
	employee: str,
	amount: float,
	cash_account: str,
	company: str | None = None,
	posting_date: str | None = None,
	memo: str | None = None,
) -> str:
	return journal.give_advance(_company(company), employee, amount, cash_account, posting_date, memo)


@frappe.whitelist()
def stock_profit(
	company: str | None = None,
	from_date: str | None = None,
	to_date: str | None = None,
	group_by: str = "supplier_item",
) -> dict:
	company = _company(company)
	_can_read_stock()
	_can_read_accounts()
	rows = reports.stock_profit(company, from_date, to_date, group_by)
	return {"rows": rows, "totals": reports.stock_profit_totals(rows)}


@frappe.whitelist()
def partner_balances(
	party_type: str = "Supplier",
	company: str | None = None,
	from_date: str | None = None,
	to_date: str | None = None,
) -> list:
	company = _company(company)
	_can_read_accounts()
	return reports.partner_balances(company, from_date, to_date, party_type)


@frappe.whitelist()
def today(company: str | None = None, date: str | None = None) -> dict:
	company = _company(company)
	_can_read_stock()
	_can_read_accounts()
	return {
		"summary": reports.today(company, date),
		"register": reports.trade_register(company, date, date),
	}


@frappe.whitelist(methods=["POST"])
def post_opening_balances(
	party_type: str, rows: str, company: str | None = None, posting_date: str | None = None
) -> str:
	return journal.post_opening_balances(_company(company), party_type, rows, posting_date)


@frappe.whitelist(methods=["POST"])
def import_opening_stock(
	content: str, company: str | None = None, posting_date: str | None = None, update_prices: int = 0
) -> dict:
	_require_stock_manager()
	return opening_stock.import_opening_stock(_company(company), content, posting_date, cint(update_prices))


def _require_stock_manager() -> None:
	if not frappe.has_permission("Stock Reconciliation", "submit"):
		frappe.throw(
			_("Posting opening stock needs the Stock Manager role. Ask the owner to add it to your user."),
			frappe.PermissionError,
		)


@frappe.whitelist(methods=["POST"])
def save_settings(values: str) -> dict:
	"""Save this company's Trader Desk options, and the site-wide average costing switch."""
	frappe.only_for(("System Manager", "Accounts Manager"))
	values = frappe.parse_json(values) or {}
	company = _company(values.get("company"))

	if frappe.db.exists("Trader Desk Company Settings", company):
		doc = frappe.get_doc("Trader Desk Company Settings", company)
	else:
		doc = frappe.new_doc("Trader Desk Company Settings")
		doc.company = company
	for field in ("walk_in_customer", "default_cash_account", "default_warehouse"):
		if field in values:
			doc.set(field, values.get(field) or None)
	if "supplier_ownership" in values:
		doc.supplier_ownership = cint(values["supplier_ownership"])
	if doc.supplier_ownership:
		doc.supplier_stock_parent = ledger.supplier_stock_parent(company)
	doc.flags.ignore_permissions = True
	doc.save()

	site = frappe.get_doc("Trader Desk Settings")
	if not site.company:
		site.company = company
	if "average_costing" in values:
		site.average_costing = cint(values["average_costing"])
		stock_settings = frappe.get_doc("Stock Settings")
		company_doc = frappe.get_doc("Company", company)
		if site.average_costing and company_doc.valuation_method != "Moving Average":
			# Items without their own method are valued by the company's default method (Kordalo
			# reads Stock Settings only when there is no company), so set it on the company.
			if not frappe.has_permission("Stock Settings", "write"):
				frappe.throw(
					_("Changing how stock is valued needs the Stock Manager role."), frappe.PermissionError
				)
			# Saved through the documents so the standard guards against changing the method
			# after stock transactions still apply.
			company_doc.valuation_method = "Moving Average"
			company_doc.flags.ignore_permissions = True
			company_doc.save()
			if stock_settings.valuation_method != "Moving Average":
				stock_settings.valuation_method = "Moving Average"
				stock_settings.save()
	site.flags.ignore_permissions = True
	site.save()
	return get_context(company)


def _can_setup():
	frappe.only_for(("System Manager", "Accounts Manager"))
	_require_stock_manager()


@frappe.whitelist(methods=["POST"])
def preview_workbook(content: str, company: str | None = None, unit: str | None = None) -> dict:
	"""What importing this workbook would create and post. Writes nothing."""
	company = _company(company)
	_can_setup()
	return workbook_import.preview(content, company, unit)


@frappe.whitelist(methods=["POST"])
def import_workbook(
	content: str,
	company: str | None = None,
	posting_date: str | None = None,
	update_prices: int = 1,
	unit: str | None = None,
) -> dict:
	_can_setup()
	return workbook_import.import_workbook(
		_company(company), content, posting_date, cint(update_prices), unit or None
	)
