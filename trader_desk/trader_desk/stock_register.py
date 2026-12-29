"""The daily stock register: opening, issued, received and closing per item, in packs.

It works like a stock-count sheet and keeps quantities only. Nothing here posts to the stock ledger
or the accounts, so it never changes the stock or profit shown elsewhere in Kordalo.
"""

import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, getdate

PRECISION = 6
MAX_DAYS = 62

ITEM_FIELDS = (
	"item_name",
	"urdu_name",
	"pack_weight",
	"weight_unit",
	"supplier_name",
	"supplier_2",
	"supplier_3",
	"opening_qty",
	"opening_date",
	"sort_order",
	"disabled",
)


def qty(value) -> float:
	# "or 0" turns -0.0 into 0.
	return flt(value, PRECISION) or 0.0


def _weight(item, closing: float) -> float | None:
	"""Total weight in kg, or None for goods counted in pieces."""
	if item.weight_unit == "Pieces" or not flt(item.pack_weight):
		return None
	return qty(closing * flt(item.pack_weight))


def register(company: str, date, stock_item: str | None = None, all_items: bool = False) -> list[dict]:
	"""One row per item for the day: opening, issued, received, correction, closing, total weight."""
	date = getdate(date)
	rows = frappe.db.sql(
		f"""
		SELECT i.name, i.item_name, i.urdu_name, i.pack_weight, i.weight_unit, i.supplier_name,
			i.sort_order, i.disabled, i.opening_date, i.opening_qty,
			COALESCE(SUM(IF(m.posting_date < %(date)s, m.received - m.issued + m.correction, 0)), 0) AS moved,
			COALESCE(SUM(IF(m.posting_date = %(date)s, m.issued, 0)), 0) AS issued,
			COALESCE(SUM(IF(m.posting_date = %(date)s, m.received, 0)), 0) AS received,
			COALESCE(SUM(IF(m.posting_date = %(date)s, m.correction, 0)), 0) AS correction
		FROM `tabTrader Stock Item` i
		LEFT JOIN `tabTrader Stock Movement` m ON m.stock_item = i.name AND m.posting_date <= %(date)s
		WHERE i.company = %(company)s {"AND i.name = %(item)s" if stock_item else ""}
		GROUP BY i.name
		ORDER BY i.sort_order ASC, i.item_name ASC
		""",
		{"company": company, "date": date, "item": stock_item},
		as_dict=True,
	)
	result = []
	for row in rows:
		row.counted = date >= getdate(row.opening_date)
		row.opening = qty(flt(row.opening_qty) + flt(row.pop("moved"))) if row.counted else 0.0
		for field in ("issued", "received", "correction"):
			row[field] = qty(row[field])
		row.closing = qty(row.opening - row.issued + row.received + row.correction)
		row.total_weight = _weight(row, row.closing)
		# A discontinued item stays visible while it still has stock or was touched that day.
		if row.disabled and not (
			stock_item or all_items or row.closing or row.issued or row.received or row.correction
		):
			continue
		result.append(row)
	return result


def _movement(company: str, stock_item: str, date):
	name = f"{stock_item}-{getdate(date)}"
	if frappe.db.exists("Trader Stock Movement", name):
		# Locked, so two people changing the same row at once cannot undo each other's fields.
		doc = frappe.get_doc("Trader Stock Movement", name, for_update=True)
		if doc.company != company:
			frappe.throw(_("This item is not in {0}'s stock register.").format(company))
		return doc
	doc = frappe.new_doc("Trader Stock Movement")
	doc.update({"company": company, "stock_item": stock_item, "posting_date": getdate(date)})
	return doc


def _number(value, label: str) -> float:
	number = qty(value)
	if number < 0:
		frappe.throw(_("{0} cannot be negative.").format(label))
	return number


def save_row(company: str, date, stock_item: str, values: dict) -> dict:
	"""Record a day's issued / received (only the fields given), and return the row as it now stands."""
	doc = _movement(company, stock_item, date)
	if "issued" in values:
		doc.issued = _number(values["issued"], _("Issued"))
	if "received" in values:
		doc.received = _number(values["received"], _("Received"))
	if values.get("counted") not in (None, ""):
		# A recount: whatever the register expected, the shelf is right.
		counted = _number(values["counted"], _("Counted stock"))
		before = register(company, date, stock_item)
		if not before:
			frappe.throw(_("This item is not in {0}'s stock register.").format(company))
		doc.correction = qty(counted - (before[0].opening - flt(doc.issued) + flt(doc.received)))
	doc.save()
	return register(company, date, stock_item)[0]


def register_range(company: str, from_date, to_date) -> dict:
	"""The whole sheet: every item with every day of the period side by side."""
	from_date, to_date = getdate(from_date), getdate(to_date)
	days = date_diff(to_date, from_date) + 1
	if days < 1:
		frappe.throw(_("The From date is after the To date."))
	if days > MAX_DAYS:
		frappe.throw(_("Choose at most {0} days.").format(MAX_DAYS))
	dates = [getdate(add_days(from_date, n)) for n in range(days)]
	moves = {}
	for m in frappe.get_all(
		"Trader Stock Movement",
		filters={"company": company, "posting_date": ["between", [from_date, to_date]]},
		fields=["stock_item", "posting_date", "issued", "received", "correction"],
		limit=0,
	):
		moves[(m.stock_item, m.posting_date)] = m
	rows = []
	for item in register(company, from_date, all_items=True):
		balance = item.opening
		opening_date = getdate(item.opening_date)
		cells = []
		for date in dates:
			if date == opening_date and date > from_date:
				balance = qty(item.opening_qty)
			move = moves.get((item.name, date)) or frappe._dict()
			opening = balance
			balance = qty(opening - flt(move.issued) + flt(move.received) + flt(move.correction))
			cells.append(
				{
					"counted": date >= opening_date,
					"opening": opening,
					"issued": qty(move.issued),
					"received": qty(move.received),
					"correction": qty(move.correction),
					"closing": balance,
				}
			)
		if item.disabled and not (
			balance or any(c["issued"] or c["received"] or c["correction"] for c in cells)
		):
			continue
		rows.append(
			{
				"name": item.name,
				"item_name": item.item_name,
				"urdu_name": item.urdu_name,
				"days": cells,
				"closing": balance,
				"total_weight": _weight(item, balance),
			}
		)
	return {"dates": [str(d) for d in dates], "rows": rows}


def demand(company: str, date) -> list[dict]:
	"""Items to buy: nothing left at the end of the day (or less than nothing: recount those)."""
	return [row for row in register(company, date) if row.closing <= 0 and not row.disabled and row.counted]


def purchases(company: str, from_date, to_date, stock_item: str | None = None) -> list[dict]:
	"""Everything received in the period, with the supplier, weight per pack and cost.

	Supplier and weight come from the item until someone edits that day's purchase; from then on the
	day keeps its own, so a cell that was cleared stays empty.
	"""
	rows = frappe.db.sql(
		f"""
		SELECT m.name, m.posting_date, m.stock_item, m.received, m.cost,
			i.item_name, i.urdu_name, i.weight_unit,
			IF(m.purchase_edited, m.purchase_supplier, i.supplier_name) AS supplier,
			IF(m.purchase_edited, m.per_unit, IF(i.weight_unit = 'Pieces', 0, i.pack_weight)) AS per_unit
		FROM `tabTrader Stock Movement` m
		JOIN `tabTrader Stock Item` i ON i.name = m.stock_item
		WHERE m.company = %(company)s AND m.received > 0
			AND m.posting_date BETWEEN %(from)s AND %(to)s
			{"AND m.stock_item = %(item)s" if stock_item else ""}
		ORDER BY m.posting_date ASC, i.sort_order ASC, i.item_name ASC
		""",
		{"company": company, "from": getdate(from_date), "to": getdate(to_date), "item": stock_item},
		as_dict=True,
	)
	for row in rows:
		if flt(row.per_unit):
			row.gross = qty(flt(row.received) * flt(row.per_unit))
		else:
			# Goods counted in pieces have no weight to multiply by: the pieces are the total.
			row.gross = qty(row.received) if row.weight_unit == "Pieces" else None
	return rows


def save_purchase(company: str, date, stock_item: str, values: dict) -> dict:
	"""Change the supplier, weight per pack or cost of a day's purchase, and return it as it now stands."""
	doc = _movement(company, stock_item, date)
	if not flt(doc.received):
		frappe.throw(_("Nothing was received for this item on that day."))
	if not doc.purchase_edited:
		shown = purchases(company, date, date, stock_item)[0]
		doc.update({"purchase_supplier": shown.supplier, "per_unit": shown.per_unit, "purchase_edited": 1})
	if "supplier" in values:
		doc.purchase_supplier = (values["supplier"] or "").strip()
	if "per_unit" in values:
		doc.per_unit = _number(values["per_unit"], _("Per"))
	if "cost" in values:
		doc.cost = _number(values["cost"], _("Cost"))
	doc.save()
	return purchases(company, date, date, stock_item)[0]


def items(company: str) -> list[dict]:
	return frappe.get_all(
		"Trader Stock Item",
		filters={"company": company},
		fields=["name", *ITEM_FIELDS],
		order_by="sort_order asc, item_name asc",
		limit=0,
	)


def save_item(company: str, values: dict) -> str:
	if values.get("name"):
		doc = frappe.get_doc("Trader Stock Item", values["name"])
		if doc.company != company:
			frappe.throw(_("This item is not in {0}'s stock register.").format(company))
	else:
		doc = frappe.new_doc("Trader Stock Item")
		doc.company = company
	for field in ITEM_FIELDS:
		if field in values:
			doc.set(field, values[field])
	if not cint(doc.sort_order):
		last = frappe.db.get_value(
			"Trader Stock Item", {"company": company}, "sort_order", order_by="sort_order desc"
		)
		doc.sort_order = cint(last) + 1
	doc.save()
	return doc.name
