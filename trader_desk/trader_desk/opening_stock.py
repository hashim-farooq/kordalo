"""Import opening stock per supplier and item from a CSV sheet as one Opening Stock reconciliation."""

import csv
import io

import frappe
from frappe import _
from frappe.utils import flt, getdate, nowtime

from trader_desk.ledger import default_warehouse, settings, supplier_warehouse, temporary_opening_account

BATCH_SIZE = 100

COLUMNS = {
	"supplier": ("supplier",),
	"item": ("item", "item code", "item name", "product"),
	"qty": ("opening qty", "qty", "quantity"),
	"cost": ("opening cost / unit", "opening cost", "cost", "cost / unit", "rate"),
	"price": ("opening selling price / unit", "selling price", "price", "sale price"),
}


def _column(header: list[str], key: str) -> int | None:
	normalised = [h.strip().lower() for h in header]
	for alias in COLUMNS[key]:
		if alias in normalised:
			return normalised.index(alias)
	return None


def _lookup(doctype: str, value: str, title_field: str) -> str | None:
	value = (value or "").strip()
	if not value:
		return None
	return frappe.db.exists(doctype, value) or frappe.db.get_value(doctype, {title_field: value})


def selling_price_list() -> str:
	return frappe.db.get_single_value("Selling Settings", "selling_price_list") or "Standard Selling"


def set_selling_price(item_code: str, price: float) -> None:
	price_list = selling_price_list()
	existing = frappe.db.get_value(
		"Item Price", {"item_code": item_code, "price_list": price_list, "customer": ["is", "not set"]}
	)
	if existing:
		frappe.db.set_value("Item Price", existing, "price_list_rate", price)
		return
	frappe.get_doc(
		{"doctype": "Item Price", "item_code": item_code, "price_list": price_list, "price_list_rate": price}
	).insert()


def parse(content: str) -> list[dict]:
	reader = list(csv.reader(io.StringIO(content.lstrip("﻿"))))
	if not reader:
		frappe.throw(_("The file is empty."))
	header, rows = reader[0], reader[1:]
	index = {key: _column(header, key) for key in COLUMNS}
	for required in ("item", "qty"):
		if index[required] is None:
			frappe.throw(_("Missing column: {0}.").format(COLUMNS[required][0].title()))

	def cell(row, key):
		position = index[key]
		return row[position].strip() if position is not None and position < len(row) else ""

	return [
		{
			"supplier": cell(row, "supplier"),
			"item": cell(row, "item"),
			"qty": flt(cell(row, "qty").replace(",", "")),
			"cost": flt(cell(row, "cost").replace(",", "")),
			"price": flt(cell(row, "price").replace(",", "")),
		}
		for row in rows
		if any(c.strip() for c in row)
	]


def import_opening_stock(company: str, content: str, posting_date=None, update_prices: bool = False) -> dict:
	return post_opening_stock(company, parse(content), posting_date, update_prices)


def _has_moved(item_code: str, warehouse: str) -> bool:
	return bool(
		frappe.db.exists(
			"Stock Ledger Entry", {"item_code": item_code, "warehouse": warehouse, "is_cancelled": 0}
		)
	)


def post_opening_stock(
	company: str, parsed: list[dict], posting_date=None, update_prices: bool = False
) -> dict:
	"""Post rows of {supplier, item, qty, cost, price} as one Opening Stock reconciliation."""
	ownership = settings(company).supplier_ownership
	unknown_suppliers, unknown_items = set(), set()
	totals: dict[tuple, list[float]] = {}
	prices: dict[str, float] = {}

	for row in parsed:
		item_code = _lookup("Item", row["item"], "item_name")
		supplier = _lookup("Supplier", row["supplier"], "supplier_name") if row["supplier"] else None
		if not item_code:
			unknown_items.add(row["item"])
			continue
		if row["supplier"] and not supplier:
			unknown_suppliers.add(row["supplier"])
			continue
		if row["qty"] <= 0:
			continue
		warehouse = (
			supplier_warehouse(company, supplier) if ownership and supplier else default_warehouse(company)
		)
		qty_value = totals.setdefault((item_code, warehouse), [0.0, 0.0])
		qty_value[0] += row["qty"]
		qty_value[1] += row["qty"] * row["cost"]
		if row["price"] > 0:
			prices[item_code] = row["price"]

	if not totals:
		frappe.throw(_("No rows could be imported."))

	from kordalo.stock.utils import get_stock_balance

	posting_time = nowtime()
	rows = []
	for (item_code, warehouse), (qty, value) in totals.items():
		# The stock already there on the posting date (not today), so back-dated imports add up.
		old_qty, old_rate = get_stock_balance(
			item_code, warehouse, getdate(posting_date), posting_time, with_valuation_rate=True
		)[:2]
		new_qty = flt(old_qty) + qty
		new_value = flt(old_qty) * flt(old_rate) + value
		rows.append(
			{
				"item_code": item_code,
				"warehouse": warehouse,
				"qty": new_qty,
				"valuation_rate": flt(new_value / new_qty, 6) if new_qty else 0,
			}
		)

	# Kordalo refuses "Opening Stock" for an item that already moved in that warehouse; those rows
	# go in as a normal reconciliation against the same Temporary Opening account.
	fresh = [row for row in rows if not _has_moved(row["item_code"], row["warehouse"])]
	moved = [row for row in rows if row not in fresh]

	# Kordalo submits reconciliations of more than 100 rows in the background; batches of
	# BATCH_SIZE post at once, so the import finishes (or fails) as a whole.
	names = []
	for purpose, group in (("Opening Stock", fresh), ("Stock Reconciliation", moved)):
		for start in range(0, len(group), BATCH_SIZE):
			reconciliation = frappe.new_doc("Stock Reconciliation")
			reconciliation.update(
				{
					"company": company,
					"purpose": purpose,
					"posting_date": getdate(posting_date),
					"posting_time": posting_time,
					"set_posting_time": 1,
					"expense_account": temporary_opening_account(company),
				}
			)
			for row in group[start : start + BATCH_SIZE]:
				reconciliation.append("items", row)
			reconciliation.insert()
			reconciliation.submit()
			names.append(reconciliation.name)

	if update_prices:
		for item_code, price in prices.items():
			set_selling_price(item_code, price)

	return {
		"name": names[0],
		"names": names,
		"rows": len(totals),
		"unknown_suppliers": sorted(unknown_suppliers),
		"unknown_items": sorted(unknown_items),
	}
