"""Read-only lookups the Help assistant can make in the asker's own data.

Every lookup runs as the person asking and checks the same permissions Kordalo uses for the
matching screen: balances and sales totals need an accounts role (GL Entry read, as in Trader
Desk), stock needs Bin read, and the Stock Register needs its own doctypes. Records are found with
frappe.get_list, so their read permission and user permissions apply, and amounts are only given
for companies they can read. Nothing is written. Results are short, plain and JSON-safe; a refusal
comes back as {"error": ...} for the assistant to explain.
"""

import datetime
from typing import Any

import frappe
from frappe.permissions import get_role_permissions
from frappe.utils import flt, getdate, today

MAX_MATCHES = 5
MAX_TEXT = 140
MAX_INVOICES = 5000
MAX_DAYS = 366
MAX_ROWS = 10

NEEDS_ACCOUNTS = (
	"This person's role can't see balances or sales totals (they need an accounts role, e.g. Accounts User)."
)
NEEDS_STOCK = "This person's role can't see stock levels (they need a stock, sales or purchase role)."
NEEDS_REGISTER = (
	"This person can't open the Stock Register in any company they can see (or this Kordalo doesn't have it)."
)
NEEDS_ROLE = (
	"This person's role doesn't let them see everything this needs. Explain that it is about their role, "
	"not a fault; my_access shows what they can open."
)
SEVERAL = "Several match. Ask the person which one they mean, or look up the exact name."


DATES = {
	"from_date": {"type": "string", "description": "First day, as YYYY-MM-DD."},
	"to_date": {"type": "string", "description": "Last day, as YYYY-MM-DD."},
}

# The documents people ask about: doctype -> (date, party, total and unpaid fields; "" where it has none)
DOCUMENTS = {
	"Sales Invoice": ("posting_date", "customer", "grand_total", "outstanding_amount"),
	"Purchase Invoice": ("posting_date", "supplier", "grand_total", "outstanding_amount"),
	"POS Invoice": ("posting_date", "customer", "grand_total", "outstanding_amount"),
	"Payment Entry": ("posting_date", "party", "paid_amount", ""),
	"Journal Entry": ("posting_date", "", "total_debit", ""),
	"Quotation": ("transaction_date", "party_name", "grand_total", ""),
	"Sales Order": ("transaction_date", "customer", "grand_total", ""),
	"Delivery Note": ("posting_date", "customer", "grand_total", ""),
	"Purchase Order": ("transaction_date", "supplier", "grand_total", ""),
	"Purchase Receipt": ("posting_date", "supplier", "grand_total", ""),
	"Material Request": ("transaction_date", "", "", ""),
	"Stock Entry": ("posting_date", "", "", ""),
	"Stock Reconciliation": ("posting_date", "", "", ""),
}
# What my_access reports on, besides the documents above.
MASTERS = (
	"Customer",
	"Supplier",
	"Item",
	"Item Price",
	"Warehouse",
	"Account",
	"Employee",
	"Company",
	"User",
)
DOCSTATUS = {0: "draft (not submitted yet)", 1: "submitted", 2: "cancelled"}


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
		DATES,
	),
	_strict(
		"who_owes",
		"The customers who owe the business most, or the suppliers the business owes most, as of today, "
		"per company: each one's balance from the books, what is overdue on customers' invoices, and the "
		"total. Use it for 'who owes me the most?', 'total udhaar kitna hai?', 'whom should I chase?' or "
		"'how much do I owe suppliers?'. For one named customer or supplier use the balance lookups.",
		{"side": {"type": "string", "enum": ["customers", "suppliers"]}},
	),
	_strict(
		"purchase_summary",
		"Totals of submitted purchases between two dates (both included), per company: purchase invoices, "
		"and goods received without an invoice. Amounts are in the company's currency. At most a year.",
		DATES,
	),
	_strict(
		"profit_summary",
		"Income, cost of goods sold, other expenses and net profit between two dates (both included), per "
		"company, from the books (as in the Profit and Loss report), with the biggest expense accounts. "
		"Use it for profit, loss and expense questions. To explain a change, call it for both periods and "
		"compare. At most a year.",
		DATES,
	),
	_strict(
		"cash_and_bank",
		"What is in each cash and bank account now, per company, according to the books as of today.",
		{},
	),
	_strict(
		"top_items",
		"The best-selling items between two dates (both included), per company, by sales amount before "
		"tax, with the quantity sold in the stock unit (returns taken off). At most a year.",
		DATES,
	),
	_strict(
		"stock_alerts",
		"Stock that needs attention now: items at or below their reorder level, items with negative "
		"stock, and items that have run out.",
		{},
	),
	_strict(
		"register_stock",
		"Trader Desk's Stock Register (the daily count by hand: opening, issued, received, correction, "
		"closing). It is separate from Kordalo's own stock. For 'how much is left?' check this as well as "
		"stock_level if the business uses the register. Leave item empty for the items that have run out.",
		{
			"item": {"type": "string", "description": "The item's name, or part of it; or empty."},
			"date": {"type": "string", "description": "The day, as YYYY-MM-DD."},
		},
	),
	_strict(
		"find_document",
		"One document by its exact number (e.g. ACC-SINV-2026-00012): what it is, its status, date, "
		"party, total, unpaid amount, and what this person may do with it (submit, cancel, amend). Use it "
		"when they name a document, e.g. 'why is this invoice still unpaid?' or 'can I cancel it?'.",
		{"number": {"type": "string", "description": "The document's number (its name)."}},
	),
	_strict(
		"list_documents",
		"The newest documents of one kind this person can see, optionally only drafts (not submitted "
		"yet), unpaid or overdue ones, and optionally for one party.",
		{
			"kind": {"type": "string", "enum": list(DOCUMENTS)},
			"show": {
				"type": "string",
				"enum": ["latest", "drafts", "unpaid", "overdue"],
				"description": "unpaid and overdue are only for invoices.",
			},
			"party": {
				"type": "string",
				"description": "The exact customer or supplier name or code; empty for everyone.",
			},
		},
	),
	_strict(
		"my_access",
		"What the person asking may do in this Kordalo: their roles, companies, and which kinds of "
		"documents they can open, create, submit and cancel. Use it for 'why can't I ...?', 'what can I "
		"do here?' and permission errors, before saying a role is missing.",
		{},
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
	shown = len(frappe.local.message_log or [])
	try:
		return handler(*(arguments.get(key) for key in keys))
	except Refused as refused:
		return {"error": str(refused)}
	except frappe.PermissionError:
		return {"error": NEEDS_ROLE}
	except Exception:
		frappe.log_error(title=f"Help assistant lookup {name} failed")
		return {"error": "The lookup failed. Tell the person you couldn't check it right now."}
	finally:
		# Kordalo's own code adds a message to the screen when it refuses, even when that is caught here.
		del frappe.local.message_log[shown:]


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


def _days(from_date: Any, to_date: Any) -> tuple[datetime.date, datetime.date]:
	start, end = _date(from_date), _date(to_date)
	if end < start:
		start, end = end, start
	if (end - start).days >= MAX_DAYS:
		raise Refused("Ask for a year or less at a time.")
	return start, end


def _need_accounts() -> None:
	if not frappe.has_permission("GL Entry", "read"):
		raise Refused(NEEDS_ACCOUNTS)


def _need(*doctypes: str, role: str) -> None:
	"""Refuse, naming what is missing, unless their role can read all of these: a total that silently
	leaves out a kind of document would be wrong."""
	missing = [d for d in doctypes if not get_role_permissions(d).get("read")]
	if missing:
		raise Refused(
			f"This person's role can't see {', '.join(missing)} records, which this needs "
			f"(a role that can: {role})."
		)


def _unpaid(row, company_currency: str) -> float:
	"""outstanding_amount is in the party account's currency; the totals are in the company's."""
	amount = flt(row.get("outstanding_amount"))
	currency = row.get("party_account_currency")
	if currency and currency != company_currency:
		amount *= flt(row.get("conversion_rate")) or 1
	return amount


def _companies() -> list:
	"""Companies the person can see (their user permissions apply)."""
	companies = frappe.get_list("Company", fields=["name", "default_currency"], order_by="name asc")
	for company in companies:
		# Left out for a role that may choose a company but not open it (e.g. Auditor).
		if not company.default_currency:
			company.default_currency = frappe.get_cached_value("Company", company.name, "default_currency")
	return companies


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
	_need_accounts()
	_need(party_type, role="Accounts User")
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


INVOICE_FIELDS = [
	"name",
	"base_net_total",
	"base_grand_total",
	"is_return",
	"outstanding_amount",
	"party_account_currency",
	"conversion_rate",
]


def _unbilled(doctype: str, filters: dict) -> list:
	"""Delivery notes or purchase receipts that no invoice has counted yet.

	A return is never billed itself. When what it returns was billed, the invoice (and its credit note)
	already has it, so the return is left out here.
	"""
	rows = frappe.get_list(
		doctype,
		filters={**filters, "per_billed": 0},
		fields=["name", "base_net_total", "base_grand_total", "is_return", "return_against"],
		limit=0,
	)
	originals = {row.return_against for row in rows if row.is_return and row.return_against}
	billed = (
		set(
			frappe.get_all(
				doctype, filters={"name": ["in", list(originals)], "per_billed": [">", 0]}, pluck="name"
			)
		)
		if originals
		else set()
	)
	return [row for row in rows if not (row.is_return and row.return_against in billed)]


def _sales(company: str, start: datetime.date, end: datetime.date) -> dict[str, list]:
	"""The submitted sales of these days the person can read, by doctype; no sale is in two of them."""
	filters = {"company": company, "docstatus": 1, "posting_date": ["between", [start, end]]}
	sales = {
		"Sales Invoice": frappe.get_list(
			"Sales Invoice", filters=filters, fields=INVOICE_FIELDS, limit=MAX_INVOICES + 1
		)
	}
	# Point of Sale sales not yet closed into a Sales Invoice (closed ones are counted above).
	if frappe.db.table_exists("POS Invoice"):
		sales["POS Invoice"] = frappe.get_list(
			"POS Invoice",
			filters={**filters, "consolidated_invoice": ["is", "not set"]},
			fields=INVOICE_FIELDS,
			limit=MAX_INVOICES + 1,
		)
	# Sales made without an invoice (Trader Desk's "Sale (no invoice)"); never billed, so not
	# counted twice. They have nothing outstanding to add.
	sales["Delivery Note"] = _unbilled("Delivery Note", filters)
	return sales


def sales_summary(from_date: Any = None, to_date: Any = None) -> dict:
	_need_accounts()
	_need("Sales Invoice", "POS Invoice", "Delivery Note", role="Accounts User")
	start, end = _days(from_date, to_date)
	companies = []
	for company in _companies():
		sales = _sales(company.name, start, end)
		rows = [row for found in sales.values() for row in found]
		if not rows:
			continue
		counted = rows[:MAX_INVOICES]
		totals = {
			"company": company.name,
			"currency": company.default_currency,
			"sales": sum(1 for r in counted if not r.is_return),
			"returns": sum(1 for r in counted if r.is_return),
			"sales_without_invoice": sum(1 for r in sales["Delivery Note"] if not r.is_return),
			"net_sales": flt(sum(flt(r.base_net_total) for r in counted), 2),
			"total_with_tax": flt(sum(flt(r.base_grand_total) for r in counted), 2),
			"still_unpaid_on_invoices": flt(sum(_unpaid(r, company.default_currency) for r in counted), 2),
		}
		if len(rows) > MAX_INVOICES:
			totals["note"] = f"Only the first {MAX_INVOICES} sales were counted; ask for fewer days."
		companies.append(totals)
	return {
		"from": str(start),
		"to": str(end),
		"companies": companies or "No submitted sales in these dates that this person can see.",
	}


def purchase_summary(from_date: Any = None, to_date: Any = None) -> dict:
	_need_accounts()
	_need("Purchase Invoice", "Purchase Receipt", role="Accounts User")
	start, end = _days(from_date, to_date)
	companies = []
	for company in _companies():
		filters = {"company": company.name, "docstatus": 1, "posting_date": ["between", [start, end]]}
		invoices = frappe.get_list(
			"Purchase Invoice", filters=filters, fields=INVOICE_FIELDS, limit=MAX_INVOICES + 1
		)
		received = _unbilled("Purchase Receipt", filters)
		if not invoices and not received:
			continue
		totals = {
			"company": company.name,
			"currency": company.default_currency,
			"purchase_invoices": sum(1 for r in invoices if not r.is_return),
			"returns": sum(1 for r in invoices if r.is_return),
			"net_purchases_on_invoices": flt(sum(flt(r.base_net_total) for r in invoices), 2),
			"total_with_tax_on_invoices": flt(sum(flt(r.base_grand_total) for r in invoices), 2),
			"still_unpaid_on_invoices": flt(sum(_unpaid(r, company.default_currency) for r in invoices), 2),
			"goods_received_without_an_invoice": flt(sum(flt(r.base_net_total) for r in received), 2),
		}
		if max(len(invoices), len(received)) > MAX_INVOICES:
			totals["note"] = "Too many purchases to count them all; ask for fewer days."
		companies.append(totals)
	return {
		"from": str(start),
		"to": str(end),
		"companies": companies or "No submitted purchases in these dates that this person can see.",
	}


def _ledger(company: str, group_by: str, filters: dict) -> dict[str, float]:
	"""Debit minus credit per `group_by`, over the entries the person can read."""
	rows = frappe.get_list(
		"GL Entry",
		filters={"company": company, "is_cancelled": 0, **filters},
		fields=[group_by, {"SUM": "debit", "as": "debit"}, {"SUM": "credit", "as": "credit"}],
		group_by=group_by,
		order_by=None,
		limit=0,
	)
	return {row[group_by]: flt(row.debit) - flt(row.credit) for row in rows if row[group_by]}


def profit_summary(from_date: Any = None, to_date: Any = None) -> dict:
	_need_accounts()
	start, end = _days(from_date, to_date)
	companies = []
	for company in _companies():
		accounts = {
			row.name: row
			for row in frappe.get_all(
				"Account",
				filters={"company": company.name, "root_type": ["in", ["Income", "Expense"]]},
				fields=["name", "account_name", "root_type", "account_type"],
			)
		}
		moved = _ledger(
			company.name,
			"account",
			{"posting_date": ["between", [start, end]], "voucher_type": ["!=", "Period Closing Voucher"]},
		)
		moved = {accounts[name].name: amount for name, amount in moved.items() if name in accounts}
		if not moved:
			continue
		income = -sum(v for k, v in moved.items() if accounts[k].root_type == "Income")
		expenses = {k: v for k, v in moved.items() if accounts[k].root_type == "Expense"}
		goods = sum(v for k, v in expenses.items() if accounts[k].account_type == "Cost of Goods Sold")
		biggest = sorted(expenses.items(), key=lambda pair: -pair[1])[:MAX_ROWS]
		companies.append(
			{
				"company": company.name,
				"currency": company.default_currency,
				"income": flt(income, 2),
				"cost_of_goods_sold": flt(goods, 2),
				"other_expenses": flt(sum(expenses.values()) - goods, 2),
				"net_profit": flt(income - sum(expenses.values()), 2),
				"biggest_expenses": [
					{"account": accounts[k].account_name, "amount": flt(v, 2)}
					for k, v in biggest
					if flt(v, 2) > 0
				],
			}
		)
	return {
		"from": str(start),
		"to": str(end),
		"companies": companies
		or "No income or expenses in the books in these dates that this person can see.",
	}


def cash_and_bank() -> dict:
	_need_accounts()
	companies = []
	for company in _companies():
		accounts = frappe.get_list(
			"Account",
			filters={"company": company.name, "is_group": 0, "account_type": ["in", ["Cash", "Bank"]]},
			fields=["name", "account_name", "account_type", "disabled"],
			order_by="account_type desc, account_name asc",
			limit=0,
		)
		if not accounts:
			continue
		names = [a.name for a in accounts]
		balances = _ledger(
			company.name, "account", {"account": ["in", names], "posting_date": ["<=", today()]}
		)
		rows = [
			{"account": a.account_name, "kind": a.account_type, "balance": flt(balances.get(a.name), 2)}
			for a in accounts
			if not a.disabled or flt(balances.get(a.name), 2)
		]
		companies.append(
			{
				"company": company.name,
				"currency": company.default_currency,
				"total": flt(sum(row["balance"] for row in rows), 2),
				"accounts": rows,
			}
		)
	return {"as_of": today(), "companies": companies or "No cash or bank accounts this person can see."}


def who_owes(side: Any = None) -> dict:
	_need_accounts()
	if side not in ("customers", "suppliers"):
		raise Refused("Say customers or suppliers.")
	party_type = "Customer" if side == "customers" else "Supplier"
	_need(party_type, role="Accounts User")
	title_field = "customer_name" if party_type == "Customer" else "supplier_name"
	sign = 1 if party_type == "Customer" else -1
	titles = {
		row.name: row.get(title_field)
		for row in frappe.get_list(party_type, fields=["name", title_field], order_by=None, limit=0)
	}
	show_overdue = party_type == "Customer" and bool(get_role_permissions("Sales Invoice").get("read"))
	companies = []
	for company in _companies():
		ledger = _ledger(
			company.name,
			"party",
			{"party_type": party_type, "posting_date": ["<=", today()]},
		)
		balances = {party: flt(sign * amount, 2) for party, amount in ledger.items() if party in titles}
		owed = {party: amount for party, amount in balances.items() if amount > 0}
		if not owed:
			continue
		overdue = _overdue(company) if show_overdue else {}
		biggest = sorted(owed, key=lambda party: -owed[party])[:MAX_ROWS]
		row = {
			"company": company.name,
			"currency": company.default_currency,
			"total": flt(sum(owed.values()), 2),
			"how_many": len(owed),
			"biggest": [
				{
					"name": titles[party],
					"amount": owed[party],
					**({"overdue_on_invoices": overdue[party]} if overdue.get(party) else {}),
				}
				for party in biggest
			],
		}
		if show_overdue:
			row["total_overdue_on_invoices"] = flt(
				sum(amount for party, amount in overdue.items() if party in titles), 2
			)
		companies.append(row)
	return {
		"as_of": today(),
		"meaning": "customers owe the business"
		if party_type == "Customer"
		else "the business owes suppliers",
		"companies": companies or f"No {side} with a balance owed that this person can see.",
	}


def _past_due(doctype: str, rows: list) -> dict[str, float]:
	"""Invoice -> the part of its unpaid amount that is late, in the currency of outstanding_amount.

	Instalment by instalment, as Kordalo decides that an invoice is Overdue (is_overdue in
	sales_invoice.py): `due_date` is only the last instalment's. Rows need INSTALMENT_FIELDS.
	"""
	day = getdate()
	later: dict[str, Any] = {}
	# Once the last date has passed, everything has; before it, look at the instalments still to come.
	open_rows = [r.name for r in rows if r.due_date and getdate(r.due_date) >= day and not r.get("is_pos")]
	if open_rows:
		for part in frappe.get_all(
			"Payment Schedule",
			filters={"parenttype": doctype, "parent": ["in", open_rows]},
			fields=["parent", "due_date", "payment_amount", "base_payment_amount"],
			limit=0,
		):
			sums = later.setdefault(part.parent, frappe._dict(payment_amount=0.0, base_payment_amount=0.0))
			if getdate(part.due_date) >= day:
				sums.payment_amount += flt(part.payment_amount)
				sums.base_payment_amount += flt(part.base_payment_amount)
	late = {}
	for row in rows:
		unpaid = flt(row.outstanding_amount)
		if row.due_date and getdate(row.due_date) < day:
			amount = unpaid
		elif row.name in later:
			in_other_currency = row.party_account_currency and row.party_account_currency != row.currency
			to_come = later[row.name]["base_payment_amount" if in_other_currency else "payment_amount"]
			amount = min(unpaid, unpaid - to_come)
		else:
			amount = 0.0
		if flt(amount, 2) > 0:
			late[row.name] = flt(amount, 2)
	return late


INSTALMENT_FIELDS = ["name", "due_date", "outstanding_amount", "currency", "party_account_currency"]


def _overdue(company) -> dict[str, float]:
	"""Customer -> what is past its due date on invoices, in the company's currency."""
	rows = frappe.get_list(
		"Sales Invoice",
		filters={"company": company.name, "docstatus": 1, "outstanding_amount": [">", 0]},
		fields=[*INSTALMENT_FIELDS, "is_pos", "customer", "conversion_rate"],
		limit=0,
	)
	late = _past_due("Sales Invoice", rows)
	totals: dict[str, float] = {}
	for row in rows:
		if row.name in late:
			row.outstanding_amount = late[row.name]
			totals[row.customer] = totals.get(row.customer, 0) + _unpaid(row, company.default_currency)
	return {customer: flt(amount, 2) for customer, amount in totals.items()}


def top_items(from_date: Any = None, to_date: Any = None) -> dict:
	_need_accounts()
	_need("Sales Invoice", "POS Invoice", "Delivery Note", role="Accounts User")
	start, end = _days(from_date, to_date)
	# The lines are read without permissions (they belong to sales the person can read), so items their
	# user permissions hide are left out here.
	allowed = set(frappe.get_list("Item", pluck="name", order_by=None, limit=0))
	companies = []
	for company in _companies():
		totals: dict[str, dict] = {}
		cut = False
		for doctype, rows in _sales(company.name, start, end).items():
			cut = cut or len(rows) > MAX_INVOICES
			names = [row.name for row in rows[:MAX_INVOICES]]
			if not names:
				continue
			for line in frappe.get_all(
				f"{doctype} Item",
				filters={"parent": ["in", names], "parenttype": doctype},
				fields=["item_code", "item_name", "stock_uom", "stock_qty", "base_net_amount"],
				limit=0,
			):
				if line.item_code and line.item_code not in allowed:
					continue
				key = line.item_code or line.item_name
				item = totals.setdefault(
					key, {"item": line.item_name or key, "unit": line.stock_uom, "qty": 0.0, "amount": 0.0}
				)
				item["qty"] += flt(line.stock_qty)
				item["amount"] += flt(line.base_net_amount)
		if not totals:
			continue
		best = sorted(totals.values(), key=lambda item: -item["amount"])[:MAX_ROWS]
		company_row = {
			"company": company.name,
			"currency": company.default_currency,
			"items": [
				{**item, "qty": flt(item["qty"], 3), "amount": flt(item["amount"], 2)} for item in best
			],
		}
		if cut:
			company_row["note"] = f"Only the first {MAX_INVOICES} sales were counted; ask for fewer days."
		companies.append(company_row)
	return {
		"from": str(start),
		"to": str(end),
		"companies": companies or "No submitted sales in these dates that this person can see.",
	}


def _reorder_levels(items: dict) -> dict[str, list]:
	"""Item -> its reorder levels; a variant without its own uses its template's (as Kordalo's reorder job)."""
	day = getdate()
	levels: dict[str, list] = {}
	for level in frappe.get_all(
		"Item Reorder",
		filters={"parenttype": "Item"},
		fields=["parent", "warehouse", "warehouse_group", "warehouse_reorder_level", "warehouse_reorder_qty"],
		order_by="parent asc, idx asc",
		limit=0,
	):
		levels.setdefault(level.parent, []).append(level)
	in_use = {
		name: item for name, item in items.items() if not (end := getdate(item.end_of_life)) or end > day
	}
	return {
		name: levels.get(name) or (levels.get(item.variant_of, []) if item.variant_of in in_use else [])
		for name, item in in_use.items()
		if not item.has_variants
	}


def _groups(warehouses: dict) -> dict[str, set[str]]:
	"""Warehouse group -> everything under it, for the groups the person can see all of."""
	parents = dict(frappe.get_all("Warehouse", fields=["name", "parent_warehouse"], as_list=True, limit=0))
	members: dict[str, set[str]] = {}
	for warehouse in parents:
		above = parents[warehouse]
		while above:
			members.setdefault(above, set()).add(warehouse)
			above = parents.get(above)
	return {group: inside for group, inside in members.items() if inside <= warehouses.keys()}


def stock_alerts() -> dict:
	if not frappe.has_permission("Bin", "read"):
		raise Refused(NEEDS_STOCK)
	_need("Item", "Warehouse", role="Stock User")
	items = {
		row.name: row
		for row in frappe.get_list(
			"Item",
			filters={"disabled": 0, "is_stock_item": 1},
			fields=["name", "item_name", "stock_uom", "has_variants", "variant_of", "end_of_life"],
			order_by="name asc",
			limit=0,
		)
	}
	warehouses = {row.name: row for row in frappe.get_list("Warehouse", fields=["name", "disabled"], limit=0)}
	bins = [
		row
		for row in frappe.get_list(
			"Bin",
			fields=["item_code", "warehouse", "actual_qty", "projected_qty"],
			order_by="item_code asc, warehouse asc",
			limit=0,
		)
		if row.item_code in items
	]
	expected = {(row.item_code, row.warehouse): flt(row.projected_qty) for row in bins}
	totals: dict[str, float] = {}
	for row in bins:
		totals[row.item_code] = totals.get(row.item_code, 0) + flt(row.actual_qty)

	def line(item_code: str, **extra) -> dict:
		return {"item": items[item_code].item_name, "unit": items[item_code].stock_uom, **extra}

	groups = _groups(warehouses)
	reorder = []
	for item_code, levels in _reorder_levels(items).items():
		for level in levels:
			group = level.warehouse_group
			if level.warehouse not in warehouses or warehouses[level.warehouse].disabled:
				continue
			if group and group not in groups:
				continue  # they can't see all of the group, so its total would be wrong
			# No Bin means the item has never been there: nothing in stock.
			counted = groups[group] if group else {level.warehouse}
			projected = sum(expected.get((item_code, warehouse), 0.0) for warehouse in counted)
			reorder_level, reorder_qty = flt(level.warehouse_reorder_level), flt(level.warehouse_reorder_qty)
			if (reorder_level or reorder_qty) and projected <= reorder_level:
				reorder.append(
					line(
						item_code,
						warehouse=level.warehouse,
						**({"stock_counted_in_group": group} if group else {}),
						expected_stock=flt(projected),
						reorder_level=reorder_level,
						reorder_qty=reorder_qty,
					)
				)
	negative = [
		line(row.item_code, warehouse=row.warehouse, in_stock=flt(row.actual_qty))
		for row in bins
		if flt(row.actual_qty) < 0
	]
	out = [line(code) for code, total in totals.items() if not flt(total, 6)]
	return {
		name: {"how_many": len(rows), "first": rows[: MAX_ROWS * 2]}
		for name, rows in (("to_reorder", reorder), ("negative_stock", negative), ("run_out", out))
	}


REGISTER_DOCTYPES = ("Trader Stock Item", "Trader Stock Movement", "Trader Production Entry")


def has_register() -> bool:
	"""Whether this site has Trader Desk's Stock Register."""
	return "trader_desk" in frappe.get_installed_apps() and bool(
		frappe.db.table_exists("Trader Stock Item") and frappe.db.table_exists("Trader Stock Movement")
	)


def register_stock(item: Any = None, date: Any = None) -> dict:
	if not has_register() or not all(frappe.has_permission(d, "read") for d in REGISTER_DOCTYPES):
		raise Refused(NEEDS_REGISTER)
	from trader_desk import stock_register

	day, text = _date(date), _text(item).lower()
	companies = []
	for company in _companies():
		rows = [row for row in stock_register.register(company.name, day) if row.counted]
		if not rows:
			continue
		if text:
			rows = [
				row
				for row in rows
				if text in (row.item_name or "").lower() or text in (row.urdu_name or "").lower()
			]
		else:
			rows = [row for row in rows if row.closing <= 0 and not row.disabled]
		companies.append(
			{
				"company": company.name,
				"how_many": len(rows),
				"items": [
					{
						"item": row.item_name,
						"opening": row.opening,
						"issued": row.issued,
						"received": row.received,
						"correction": row.correction,
						"closing": row.closing,
						**(
							{"total_weight": row.total_weight, "weight_unit": row.weight_unit}
							if row.total_weight
							else {}
						),
					}
					for row in rows[: MAX_ROWS * 2]
				],
			}
		)
	return {
		"day": str(day),
		"showing": f"items matching '{_text(item)}'" if text else "items with nothing left",
		"companies": companies or "The Stock Register has no items on this day.",
	}


def _document(doctype: str, row) -> dict:
	date_field, party_field, total_field, unpaid_field = DOCUMENTS[doctype]
	found = {
		"number": row.name,
		"kind": doctype,
		"state": DOCSTATUS.get(row.docstatus, ""),
		"status": row.get("status") or "",
		"date": str(row.get(date_field) or ""),
	}
	if row.get("is_return"):
		found["is_return"] = True
	if party_field and row.get(party_field):
		found["party"] = row.get(party_field)
	if total_field:
		found["total"] = flt(row.get(total_field), 2)
	if row.get("currency"):
		found["currency"] = row.currency
	if unpaid_field and row.docstatus == 1:
		found["unpaid"] = flt(row.get(unpaid_field), 2)
		# The unpaid amount is in the currency the party's account is kept in, not always the invoice's.
		if row.get("party_account_currency"):
			found["unpaid_currency"] = row.party_account_currency
		if row.get("due_date"):
			found["due_date"] = str(row.due_date)
	return found


def _document_fields(doctype: str) -> list[str]:
	meta = frappe.get_meta(doctype)
	wanted = [*DOCUMENTS[doctype], "status", "currency", "party_account_currency", "due_date", "is_return"]
	return ["name", "docstatus", *(f for f in dict.fromkeys(wanted) if f and meta.has_field(f))]


def find_document(number: Any = None) -> dict:
	number = _text(number)
	if not number:
		raise Refused("Say which document (its number).")
	for doctype in DOCUMENTS:
		if not frappe.has_permission(doctype, "read"):
			continue
		rows = frappe.get_list(doctype, filters={"name": number}, fields=_document_fields(doctype), limit=1)
		if not rows:
			continue
		doc = frappe.get_doc(doctype, rows[0].name)
		actions = {0: ("write", "submit", "delete"), 1: ("cancel",), 2: ("amend",)}[doc.docstatus]
		return {
			**_document(doctype, rows[0]),
			"this_person_may": [action for action in actions if doc.has_permission(action)]
			or "only look at it",
		}
	# The same answer whether it doesn't exist or they may not see it.
	raise Refused(f"No document numbered '{number}' that this person can see.")


def list_documents(kind: Any = None, show: Any = None, party: Any = None) -> dict:
	if kind not in DOCUMENTS:
		raise Refused("There is no such kind of document here.")
	if not frappe.has_permission(kind, "read"):
		raise Refused(f"This person's role can't see {kind} documents.")
	date_field, party_field, _total, unpaid_field = DOCUMENTS[kind]
	filters: dict[str, Any] = {"docstatus": ["<", 2]}
	if show == "drafts":
		filters["docstatus"] = 0
	elif show in ("unpaid", "overdue"):
		if not unpaid_field:
			raise Refused(f"{kind} documents have no unpaid amount; ask for invoices.")
		filters.update({"docstatus": 1, unpaid_field: [">", 0]})
	if party := _text(party):
		if not party_field:
			raise Refused(f"{kind} documents have no customer or supplier.")
		party_type = {"customer": "Customer", "supplier": "Supplier"}.get(party_field)
		if party_type:
			row, several = _find(party_type, party, f"{party_type.lower()}_name")
			if several:
				return several
			party = row.name
		filters[party_field] = party
	fields = _document_fields(kind)
	late: dict[str, float] = {}
	if show == "overdue":
		if frappe.get_meta(kind).has_field("is_pos"):
			fields.append("is_pos")
		rows = frappe.get_list(kind, filters=filters, fields=fields, order_by="due_date asc", limit=0)
		late = _past_due(kind, rows)
		rows = [row for row in rows if row.name in late]
	else:
		rows = frappe.get_list(
			kind,
			filters=filters,
			fields=fields,
			order_by=f"{date_field} desc, creation desc",
			limit=MAX_ROWS + 1,
		)
	documents = [
		{**_document(kind, row), **({"overdue": late[row.name]} if late else {})} for row in rows[:MAX_ROWS]
	]
	return {
		"kind": kind,
		"show": show,
		"documents": documents or "None that this person can see.",
		**({"note": f"There are more than {MAX_ROWS}; these are the first."} if len(rows) > MAX_ROWS else {}),
	}


def my_access() -> dict:
	roles = sorted(set(frappe.get_roles()) - {"All", "Guest", "Desk User", "Administrator"})
	can: dict[str, list[str]] = {}
	for doctype in (*DOCUMENTS, *MASTERS, *(REGISTER_DOCTYPES if has_register() else ())):
		meta = frappe.get_meta(doctype)
		actions = ["read", "create", "write"]
		if meta.is_submittable:
			actions += ["submit", "cancel"]
		# What their roles allow. Not frappe.has_permission: it also says yes when a single record is shared
		# with them, as everyone's own User is.
		allowed = get_role_permissions(meta)
		own = allowed.get("if_owner") or {}
		can[doctype] = [
			f"{action} (only their own)" if action in own else action
			for action in actions
			if allowed.get(action) or action in own
		]
	return {
		"roles": roles,
		"is_administrator_of_this_kordalo": "System Manager" in roles,
		"companies": [company.name for company in _companies()]
		if any(frappe.has_permission("Company", right) for right in ("read", "select"))
		else [],
		"can": {doctype: actions for doctype, actions in can.items() if actions},
		"cannot_open": [doctype for doctype, actions in can.items() if not actions],
	}


def tools() -> list[dict]:
	"""The lookups offered on this site."""
	return [tool for tool in TOOLS if tool["name"] != "register_stock" or has_register()]


# name -> (function, the argument names it takes, in order; the same as the tool's input_schema)
HANDLERS = {
	"customer_balance": (customer_balance, ("customer",)),
	"supplier_balance": (supplier_balance, ("supplier",)),
	"stock_level": (stock_level, ("item",)),
	"sales_summary": (sales_summary, ("from_date", "to_date")),
	"who_owes": (who_owes, ("side",)),
	"purchase_summary": (purchase_summary, ("from_date", "to_date")),
	"profit_summary": (profit_summary, ("from_date", "to_date")),
	"cash_and_bank": (cash_and_bank, ()),
	"top_items": (top_items, ("from_date", "to_date")),
	"stock_alerts": (stock_alerts, ()),
	"register_stock": (register_stock, ("item", "date")),
	"find_document": (find_document, ("number",)),
	"list_documents": (list_documents, ("kind", "show", "party")),
	"my_access": (my_access, ()),
}
