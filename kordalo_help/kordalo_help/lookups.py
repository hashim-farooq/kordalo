"""Read-only lookups the Help assistant can make in the asker's own data.

Every lookup runs as the person asking and checks the same permissions Kordalo uses for the
matching screen: balances and sales totals need an accounts role (GL Entry read, as in Trader
Desk), stock needs Bin read. Records are found with frappe.get_list, so their read permission and
user permissions apply, and amounts are only given for companies they can read. Nothing is
written. Results are short, plain and JSON-safe; a refusal comes back as {"error": ...} for the
assistant to explain.
"""

import datetime
from typing import Any

import frappe
from frappe.utils import flt, today

MAX_MATCHES = 5
MAX_TEXT = 140
MAX_INVOICES = 5000
MAX_DAYS = 366

NEEDS_ACCOUNTS = (
	"This person's role can't see balances or sales totals (they need an accounts role, e.g. Accounts User)."
)
NEEDS_STOCK = "This person's role can't see stock levels (they need a stock, sales or purchase role)."
SEVERAL = "Several match. Ask the person which one they mean, or look up the exact name."


def _strict(name: str, description: str, properties: dict) -> dict:
	return {
		"name": name,
		"description": description,
		"strict": True,
		"input_schema": {
			"type": "object",
			"properties": properties,
			"required": list(properties),
			"additionalProperties": False,
		},
	}


TOOLS = [
	_strict(
		"customer_balance",
		"What one customer owes the business (or is owed), per company, from the books as of today. "
		"Use it for questions like 'how much does Ali owe?' or 'Bilal ka kitna udhaar hai?'.",
		{"customer": {"type": "string", "description": "The customer's name, or part of it."}},
	),
	_strict(
		"supplier_balance",
		"What the business owes one supplier (or is owed), per company, from the books as of today.",
		{"supplier": {"type": "string", "description": "The supplier's name, or part of it."}},
	),
	_strict(
		"stock_level",
		"How much of one item is in stock now, per warehouse, in the item's stock unit.",
		{"item": {"type": "string", "description": "The item's name or code, or part of it."}},
	),
	_strict(
		"sales_summary",
		"Totals of submitted sales between two dates (both included), per company: sales invoices, "
		"Point of Sale sales not yet closed into an invoice, and sales made without an invoice. Amounts "
		"are in the company's currency. Work out the dates from today's "
		"date given in the question (e.g. 'today', 'this week', 'this month'). At most a year.",
		{
			"from_date": {"type": "string", "description": "First day, as YYYY-MM-DD."},
			"to_date": {"type": "string", "description": "Last day, as YYYY-MM-DD."},
		},
	),
]


class Refused(Exception):
	"""A lookup the person may not make, or that can't be answered; the message is for the model."""


def run(name: str, arguments: Any) -> dict:
	"""Run one lookup for the person asking. Never raises."""
	if name not in HANDLERS:
		return {"error": "There is no such lookup."}
	handler, keys = HANDLERS[name]
	arguments = arguments if isinstance(arguments, dict) else {}
	try:
		return handler(*(arguments.get(key) for key in keys))
	except Refused as refused:
		return {"error": str(refused)}
	except Exception:
		frappe.log_error(title=f"Help assistant lookup {name} failed")
		return {"error": "The lookup failed. Tell the person you couldn't check it right now."}


def summary(name: str, arguments: Any) -> str:
	"""A short line for the owner's inbox, e.g. 'customer balance: Ali'."""
	arguments = arguments if isinstance(arguments, dict) else {}
	values = ", ".join(_text(value) for value in arguments.values() if _text(value))
	return f"{name.replace('_', ' ')}: {values}" if values else name.replace("_", " ")


# ---------------------------------------------------------------- helpers


def _text(value: Any) -> str:
	return " ".join(str(value or "").split())[:MAX_TEXT]


def _date(value: Any) -> datetime.date:
	# Not frappe.utils.getdate: it shows the person an "Invalid Date" message even when caught.
	try:
		return datetime.date.fromisoformat(_text(value))
	except ValueError:
		raise Refused("Give both dates as real days, written YYYY-MM-DD.") from None


def _companies() -> list:
	"""Companies the person can read (their user permissions apply)."""
	return frappe.get_list("Company", fields=["name", "default_currency"], order_by="name asc")


def _find(doctype: str, text: Any, title_field: str):
	"""The one record matching `text` that the person can read; else a list of choices, or Refused."""
	text = _text(text)
	if not text:
		raise Refused(f"Say which {doctype.lower()}.")
	fields = ["name", title_field]
	for exact in ({"name": text}, {title_field: text}):
		rows = frappe.get_list(doctype, filters=exact, fields=fields, limit=2)
		if len(rows) == 1:
			return rows[0], None
	like = f"%{text}%"
	rows = frappe.get_list(
		doctype,
		or_filters={"name": ["like", like], title_field: ["like", like]},
		fields=fields,
		order_by=f"{title_field} asc",
		limit=MAX_MATCHES + 1,
	)
	if not rows:
		raise Refused(f"No {doctype.lower()} matching '{text}' that this person can see.")
	if len(rows) > 1:
		choices = [{"name": row.name, "title": row.get(title_field)} for row in rows[:MAX_MATCHES]]
		return None, {"matches": choices, "note": SEVERAL}
	return rows[0], None


def _party_balance(party_type: str, text: Any) -> dict:
	if not frappe.has_permission("GL Entry", "read"):
		raise Refused(NEEDS_ACCOUNTS)
	title_field = "customer_name" if party_type == "Customer" else "supplier_name"
	party, several = _find(party_type, text, title_field)
	if several:
		return several
	balances = []
	for company in _companies():
		total = frappe.db.sql(
			"""SELECT SUM(debit - credit) FROM `tabGL Entry`
			WHERE company = %s AND party_type = %s AND party = %s AND is_cancelled = 0
				AND posting_date <= %s""",
			(company.name, party_type, party.name, today()),
		)[0][0]
		if total is None:
			continue
		# Debit balance: a customer owes the business; for a supplier the business owes them.
		amount = flt(total, 2) if party_type == "Customer" else flt(-flt(total), 2)
		if party_type == "Customer":
			meaning = (
				"they owe the business"
				if amount > 0
				else "the business owes them"
				if amount < 0
				else "settled"
			)
		else:
			meaning = (
				"the business owes them"
				if amount > 0
				else "they owe the business"
				if amount < 0
				else "settled"
			)
		balances.append(
			{
				"company": company.name,
				"currency": company.default_currency,
				"amount": abs(amount),
				"meaning": meaning,
			}
		)
	return {
		party_type.lower(): party.name,
		"name": party.get(title_field),
		"as_of": today(),
		"balances": balances or "No entries in the books for this " + party_type.lower() + ".",
	}


# ---------------------------------------------------------------- lookups


def customer_balance(customer: Any = None) -> dict:
	return _party_balance("Customer", customer)


def supplier_balance(supplier: Any = None) -> dict:
	return _party_balance("Supplier", supplier)


def stock_level(item: Any = None) -> dict:
	if not frappe.has_permission("Bin", "read"):
		raise Refused(NEEDS_STOCK)
	row, several = _find("Item", item, "item_name")
	if several:
		return several
	bins = frappe.get_list(
		"Bin",
		filters={"item_code": row.name},
		fields=["warehouse", "actual_qty", "reserved_qty", "projected_qty"],
		order_by="warehouse asc",
		limit=50,
	)
	warehouses = [
		{
			"warehouse": b.warehouse,
			"in_stock": flt(b.actual_qty),
			"reserved": flt(b.reserved_qty),
			"expected_after_orders": flt(b.projected_qty),
		}
		for b in bins
		if flt(b.actual_qty) or flt(b.projected_qty) or flt(b.reserved_qty)
	]
	return {
		"item": row.name,
		"name": row.item_name,
		"unit": frappe.db.get_value("Item", row.name, "stock_uom"),
		"total_in_stock": flt(sum(w["in_stock"] for w in warehouses)),
		"warehouses": warehouses or "None in stock in any warehouse this person can see.",
	}


def sales_summary(from_date: Any = None, to_date: Any = None) -> dict:
	if not frappe.has_permission("GL Entry", "read"):
		raise Refused(NEEDS_ACCOUNTS)
	start, end = _date(from_date), _date(to_date)
	if end < start:
		start, end = end, start
	if (end - start).days >= MAX_DAYS:
		raise Refused("Ask for a year or less at a time.")
	companies = []
	for company in _companies():
		filters = {"company": company.name, "docstatus": 1, "posting_date": ["between", [start, end]]}
		invoice_fields = [
			"base_net_total",
			"base_grand_total",
			"is_return",
			"outstanding_amount",
			"party_account_currency",
			"conversion_rate",
		]
		rows = frappe.get_list(
			"Sales Invoice", filters=filters, fields=invoice_fields, limit=MAX_INVOICES + 1
		)
		# Point of Sale sales not yet closed into a Sales Invoice (closed ones are counted above).
		if frappe.db.table_exists("POS Invoice"):
			rows += frappe.get_list(
				"POS Invoice",
				filters={**filters, "consolidated_invoice": ["is", "not set"]},
				fields=invoice_fields,
				limit=MAX_INVOICES + 1,
			)
		# Sales made without an invoice (Trader Desk's "Sale (no invoice)"); never billed, so not
		# counted twice. They have nothing outstanding to add.
		unbilled = frappe.get_list(
			"Delivery Note",
			filters={**filters, "per_billed": 0},
			fields=["base_net_total", "base_grand_total", "is_return"],
			limit=MAX_INVOICES + 1,
		)
		rows += unbilled
		if not rows:
			continue
		counted = rows[:MAX_INVOICES]

		def unpaid(row) -> float:
			# outstanding_amount is in the party account's currency; the totals are in the company's.
			amount = flt(row.get("outstanding_amount"))
			currency = row.get("party_account_currency")
			if currency and currency != company.default_currency:
				amount *= flt(row.get("conversion_rate")) or 1
			return amount

		totals = {
			"company": company.name,
			"currency": company.default_currency,
			"sales": sum(1 for r in counted if not r.is_return),
			"returns": sum(1 for r in counted if r.is_return),
			"sales_without_invoice": sum(1 for r in unbilled if not r.is_return),
			"net_sales": flt(sum(flt(r.base_net_total) for r in counted), 2),
			"total_with_tax": flt(sum(flt(r.base_grand_total) for r in counted), 2),
			"still_unpaid_on_invoices": flt(sum(unpaid(r) for r in counted), 2),
		}
		if len(rows) > MAX_INVOICES:
			totals["note"] = f"Only the first {MAX_INVOICES} sales were counted; ask for fewer days."
		companies.append(totals)
	return {
		"from": str(start),
		"to": str(end),
		"companies": companies or "No submitted sales in these dates that this person can see.",
	}


# name -> (function, the argument names it takes, in order; the same as the tool's input_schema)
HANDLERS = {
	"customer_balance": (customer_balance, ("customer",)),
	"supplier_balance": (supplier_balance, ("supplier",)),
	"stock_level": (stock_level, ("item",)),
	"sales_summary": (sales_summary, ("from_date", "to_date")),
}
