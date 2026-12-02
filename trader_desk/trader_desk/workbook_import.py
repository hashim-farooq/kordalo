"""Bring a trader's Excel workbook (the "BDF" layout) into Kordalo.

Reads the Supplier-Item Stock, Supplier Ledger Summary, Profit Entries and Suppliers-New tabs,
creates the suppliers and items that do not exist yet, and posts the opening stock and the
suppliers' opening balances. ``preview`` reports what would happen without writing anything.
"""

import base64
import io
import re

import frappe
from frappe import _
from frappe.utils import flt, getdate

from trader_desk.journal import post_opening_balances
from trader_desk.opening_stock import post_opening_stock

MAX_NAME = 140


def clean(value) -> str:
	return re.sub(r"\s+", " ", str(value or "")).strip()[:MAX_NAME]


def _load(content):
	from openpyxl import load_workbook

	if isinstance(content, str):
		content = base64.b64decode(content.split(",", 1)[-1])
	try:
		return load_workbook(io.BytesIO(content), data_only=True, read_only=True)
	except Exception:
		frappe.throw(_("This is not an Excel workbook (.xlsx) that can be read."))


def _header(ws, wanted: dict[str, tuple[str, ...]], max_scan: int = 10):
	"""Find the header row and the column index of each wanted field (case-insensitive prefix match)."""
	for row_no, row in enumerate(ws.iter_rows(min_row=1, max_row=max_scan, values_only=True), start=1):
		labels = [clean(c).lower() for c in row]
		found = {}
		for key, prefixes in wanted.items():
			for i, label in enumerate(labels):
				if label and any(label.startswith(p) for p in prefixes):
					found[key] = i
					break
		if "supplier" in found and len(found) == len(wanted):
			return row_no, found
	return None, None


def _rows(wb, sheet: str, wanted: dict[str, tuple[str, ...]]):
	if sheet not in wb.sheetnames:
		return []
	ws = wb[sheet]
	header_row, cols = _header(ws, wanted)
	if not header_row:
		return []
	result = []
	for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
		record = {key: (row[i] if i < len(row) else None) for key, i in cols.items()}
		if clean(record.get("supplier")):
			result.append(record)
	return result


def read_workbook(content) -> dict:
	wb = _load(content)
	stock = _rows(
		wb,
		"Supplier-Item Stock",
		{
			"supplier": ("supplier",),
			"item": ("item",),
			"qty": ("opening stock qty",),
			"cost": ("opening cost",),
			"price": ("opening selling price",),
		},
	)
	balances = _rows(
		wb, "Supplier Ledger Summary", {"supplier": ("supplier",), "opening": ("opening balance",)}
	)
	entries = _rows(wb, "Profit Entries", {"supplier": ("supplier",), "item": ("item",), "date": ("date",)})
	entry_qty = _rows(
		wb,
		"Profit Entries",
		{
			"supplier": ("supplier",),
			"item": ("item",),
			"opening": ("opening qty",),
			"purchase": ("purchase qty",),
			"sold": ("sold qty",),
			"by_amount": ("sales without gram",),
		},
	)
	vendors = []
	if "Suppliers-New" in wb.sheetnames:
		for row in wb["Suppliers-New"].iter_rows(min_row=3, values_only=True):
			if len(row) > 2 and clean(row[2]):
				vendors.append(clean(row[2]))

	suppliers, items = {}, {}
	for name in [clean(r["supplier"]) for r in stock + balances + entries] + vendors:
		if name and not name.startswith("="):
			suppliers.setdefault(name.lower(), name)
	for name in [clean(r.get("item")) for r in stock + entries]:
		if name and not name.startswith("="):
			items.setdefault(name.lower(), name)

	opening_stock = [
		{
			"supplier": clean(r["supplier"]),
			"item": clean(r["item"]),
			"qty": flt(r["qty"]),
			"cost": flt(r["cost"]),
			"price": flt(r["price"]),
		}
		for r in stock
		if clean(r.get("item")) and flt(r.get("qty")) > 0
	]
	opening_balances = [
		{"party": clean(r["supplier"]), "amount": flt(r["opening"])}
		for r in balances
		if flt(r.get("opening"))
	]
	weighed = set()
	for r in stock:
		if _fractional(r.get("qty")):
			weighed.add(clean(r.get("item")).lower())
	for r in entry_qty:
		if any(_fractional(r.get(k)) for k in ("opening", "purchase", "sold")) or flt(r.get("by_amount")):
			weighed.add(clean(r.get("item")).lower())
	dates = sorted(getdate(r["date"]) for r in entries if r.get("date"))
	return {
		"suppliers": sorted(suppliers.values(), key=str.lower),
		"items": sorted(items.values(), key=str.lower),
		"opening_stock": opening_stock,
		"opening_balances": opening_balances,
		"weighed_items": sorted({items[k] for k in weighed if k in items}, key=str.lower),
		"history_rows": len(entries),
		"history_from": str(dates[0]) if dates else None,
		"history_to": str(dates[-1]) if dates else None,
	}


def _fractional(value) -> bool:
	try:
		number = float(value)
	except (TypeError, ValueError):
		return False
	return abs(number - round(number)) > 1e-9


def weight_uom(preferred: str | None = None) -> str | None:
	"""A unit that allows fractions, for goods sold by weight (Kg unless asked otherwise)."""
	for name in (preferred, "Kg", "Kilogram", "Gram"):
		if not name:
			continue
		if frappe.db.get_value("UOM", name, "must_be_whole_number") == 0:
			return name
	return frappe.db.get_value("UOM", {"must_be_whole_number": 0, "enabled": 1}, order_by="name asc")


def _existing_supplier(name: str) -> str | None:
	return frappe.db.get_value("Supplier", {"supplier_name": name}) or frappe.db.exists("Supplier", name)


def _existing_item(name: str) -> str | None:
	return frappe.db.exists("Item", name) or frappe.db.get_value("Item", {"item_name": name})


def _leaf(doctype: str, preferred: str | None) -> str:
	if preferred and frappe.db.exists(doctype, preferred):
		return preferred
	return frappe.db.get_value(doctype, {"is_group": 0}, "name", order_by="lft asc")


def create_supplier(name: str) -> str:
	group = _leaf("Supplier Group", frappe.db.get_single_value("Buying Settings", "supplier_group"))
	doc = frappe.get_doc({"doctype": "Supplier", "supplier_name": name, "supplier_group": group})
	doc.insert()
	return doc.name


def create_item(name: str, by_weight: bool = False, unit: str | None = None) -> str:
	group = _leaf("Item Group", frappe.db.get_single_value("Stock Settings", "item_group"))
	uom = (
		(by_weight and weight_uom(unit)) or frappe.db.get_single_value("Stock Settings", "stock_uom") or "Nos"
	)
	doc = frappe.get_doc(
		{
			"doctype": "Item",
			"item_code": name,
			"item_name": name,
			"item_group": group,
			"stock_uom": uom,
			"is_stock_item": 1,
			"include_item_in_manufacturing": 0,
			"valuation_method": "Moving Average",
		}
	)
	doc.insert()
	return doc.name


def _stocked(company: str, supplier: str | None, item: str) -> bool:
	"""Whether this supplier-item already has stock, so importing again never doubles it."""
	from trader_desk.ledger import default_warehouse, settings

	item_code = _existing_item(item)
	if not item_code:
		return False
	supplier_id = _existing_supplier(supplier) if supplier else None
	if settings(company).supplier_ownership and supplier_id:
		warehouse = frappe.db.get_value(
			"Warehouse", {"company": company, "trader_supplier": supplier_id, "is_group": 0}
		)
		if not warehouse:
			return False
	else:
		warehouse = default_warehouse(company)
	return (
		flt(frappe.db.get_value("Bin", {"item_code": item_code, "warehouse": warehouse}, "actual_qty")) != 0
	)


def has_opening_balance(company: str, party_type: str, party: str | None) -> bool:
	"""Whether an opening balance was already posted for this party, so importing again never doubles it."""
	if not party:
		return False
	entry = frappe.qb.DocType("Journal Entry")
	line = frappe.qb.DocType("Journal Entry Account")
	return bool(
		frappe.qb.from_(line)
		.join(entry)
		.on(entry.name == line.parent)
		.select(line.name)
		.where(
			(entry.docstatus == 1)
			& (entry.is_opening == "Yes")
			& (entry.company == company)
			& (line.party_type == party_type)
			& (line.party == party)
		)
		.limit(1)
		.run()
	)


def split_opening_stock(company: str, rows: list[dict]) -> tuple[list, list, list]:
	ready, missing_cost, already = [], [], []
	for row in rows:
		if row["cost"] <= 0:
			missing_cost.append(row)
		elif _stocked(company, row["supplier"], row["item"]):
			already.append(row)
		else:
			ready.append(row)
	return ready, missing_cost, already


def _label(row: dict) -> str:
	return f"{row['supplier']} / {row['item']}"


def preview(content, company: str | None = None, unit: str | None = None) -> dict:
	data = read_workbook(content)
	ready, missing_cost, already = (
		split_opening_stock(company, data["opening_stock"])
		if company
		else (
			data["opening_stock"],
			[],
			[],
		)
	)
	new_balances = [
		r
		for r in data["opening_balances"]
		if not (company and has_opening_balance(company, "Supplier", _existing_supplier(r["party"])))
	]
	new_suppliers = [s for s in data["suppliers"] if not _existing_supplier(s)]
	new_items = [i for i in data["items"] if not _existing_item(i)]
	weighed = set(data["weighed_items"])
	return {
		"suppliers": len(data["suppliers"]),
		"new_suppliers": new_suppliers,
		"items": len(data["items"]),
		"new_items": new_items,
		"new_items_by_weight": [i for i in new_items if i in weighed],
		"weight_uom": weight_uom(unit),
		"opening_stock_rows": len(ready),
		"opening_stock_value": flt(sum(r["qty"] * r["cost"] for r in ready), 2),
		"missing_cost": [_label(r) for r in missing_cost],
		"already_stocked": [_label(r) for r in already],
		"opening_balances": len(new_balances),
		"opening_balance_total": flt(sum(r["amount"] for r in new_balances), 2),
		"balances_already_posted": [r["party"] for r in data["opening_balances"] if r not in new_balances],
		"history_rows": data["history_rows"],
		"history_from": data["history_from"],
		"history_to": data["history_to"],
	}


def import_workbook(
	company: str, content, posting_date=None, update_prices: bool = True, unit: str | None = None
) -> dict:
	"""Create missing suppliers and items, then post opening stock and supplier opening balances.

	Runs in one transaction: any failure leaves nothing half-imported.
	"""
	data = read_workbook(content)
	created_suppliers, created_items = [], []
	for name in data["suppliers"]:
		if not _existing_supplier(name):
			created_suppliers.append(create_supplier(name))
	weighed = set(data["weighed_items"])
	for name in data["items"]:
		if not _existing_item(name):
			created_items.append(create_item(name, by_weight=name in weighed, unit=unit))

	ready, missing_cost, already = split_opening_stock(company, data["opening_stock"])
	stock = None
	if ready:
		stock = post_opening_stock(company, ready, posting_date, update_prices)

	balances, balances_already = None, []
	rows = []
	for r in data["opening_balances"]:
		party = _existing_supplier(r["party"])
		if has_opening_balance(company, "Supplier", party):
			balances_already.append(r["party"])
		else:
			rows.append({"party": party, "amount": r["amount"]})
	if rows:
		balances = post_opening_balances(company, "Supplier", rows, posting_date)

	return {
		"created_suppliers": len(created_suppliers),
		"created_items": len(created_items),
		"opening_stock": stock,
		"opening_balances": balances,
		"skipped_missing_cost": [_label(r) for r in missing_cost],
		"skipped_already_stocked": [_label(r) for r in already],
		"skipped_balances_already_posted": balances_already,
		"history_rows_not_imported": data["history_rows"],
	}
