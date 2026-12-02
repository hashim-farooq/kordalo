"""One-step purchases and sales: each call creates the real invoice (or receipt / delivery note)
with stock, so the general ledger, stock ledger and every standard report stay consistent."""

import frappe
from frappe import _
from frappe.utils import flt, getdate, nowtime

from trader_desk.ledger import default_warehouse, purchase_warehouse, settings
from trader_desk.payments import make_payment


def _lines(lines) -> list[dict]:
	if isinstance(lines, str):
		lines = frappe.parse_json(lines)
	valid = [frappe._dict(line) for line in (lines or []) if line and line.get("item_code")]
	return valid


def _check_item(item_code: str):
	item = frappe.get_cached_value(
		"Item", item_code, ["is_stock_item", "disabled", "item_name"], as_dict=True
	)
	if not item:
		frappe.throw(_("Unknown item {0}.").format(item_code))
	if item.disabled:
		frappe.throw(_("Item {0} is disabled.").format(item_code))
	if not item.is_stock_item:
		frappe.throw(_("Item {0} does not keep stock.").format(item_code))
	return item


def quantity_from_amount(line) -> float:
	"""Selling by rupee amount: with no quantity, quantity = amount ÷ rate."""
	qty = flt(line.get("qty"))
	if qty <= 0 and flt(line.get("amount")) > 0 and flt(line.get("rate")) > 0:
		qty = flt(flt(line.get("amount")) / flt(line.get("rate")), 3)
	return qty


def discount_percent(qty: float, rate: float, discount_amount: float) -> float:
	gross = flt(qty) * flt(rate)
	if gross <= 0 or flt(discount_amount) <= 0:
		return 0.0
	return flt(min(flt(discount_amount) / gross * 100, 100), 6)


def _base_doc(doctype: str, company: str, posting_date, party_field: str, party: str):
	doc = frappe.new_doc(doctype)
	doc.update(
		{
			"company": company,
			party_field: party,
			"posting_date": getdate(posting_date),
			"posting_time": nowtime(),
			"set_posting_time": 1,
			"ignore_pricing_rule": 1,
		}
	)
	return doc


def quick_purchase(
	company: str,
	supplier: str,
	lines,
	posting_date=None,
	post_bill: bool = True,
	paid_from: str | None = None,
) -> dict:
	lines = [line for line in _lines(lines) if flt(line.get("qty")) > 0]
	if not lines:
		frappe.throw(_("Add at least one item with a quantity."))
	if not frappe.db.exists("Supplier", supplier):
		frappe.throw(_("Unknown supplier {0}.").format(supplier))

	warehouse = purchase_warehouse(company, supplier)
	doctype = "Purchase Invoice" if post_bill else "Purchase Receipt"
	doc = _base_doc(doctype, company, posting_date, "supplier", supplier)
	if post_bill:
		doc.update_stock = 1
	doc.set_warehouse = warehouse

	for line in lines:
		_check_item(line.item_code)
		if flt(line.get("rate")) < 0:
			frappe.throw(_("Rate cannot be negative."))
		doc.append(
			"items",
			{
				"item_code": line.item_code,
				"qty": flt(line.qty),
				"rate": flt(line.rate),
				"price_list_rate": flt(line.rate),
				"warehouse": warehouse,
			},
		)

	doc.insert()
	doc.submit()

	payment = None
	if post_bill and paid_from:
		doc.reload()
		if flt(doc.outstanding_amount) > 0:
			payment = make_payment(
				company,
				"Supplier",
				supplier,
				doc.outstanding_amount,
				paid_from,
				doc.posting_date,
				doc.name,
				doc.name,
			)

	return {"doctype": doctype, "name": doc.name, "grand_total": doc.grand_total, "payment": payment}


def _available(item_code: str, warehouse: str) -> float:
	return flt(frappe.db.get_value("Bin", {"item_code": item_code, "warehouse": warehouse}, "actual_qty"))


def _sale_sources(company: str, item_code: str, supplier: str | None) -> list[str]:
	"""Warehouses a sale may draw from, in the order they are used."""
	if not settings(company).supplier_ownership:
		return [default_warehouse(company)]
	if supplier:
		warehouse = frappe.db.get_value(
			"Warehouse", {"company": company, "trader_supplier": supplier, "is_group": 0}
		)
		if not warehouse:
			frappe.throw(_("Supplier {0} has no stock of {1}.").format(supplier, item_code))
		return [warehouse]
	owned = frappe.get_all(
		"Bin",
		filters={"item_code": item_code, "actual_qty": [">", 0]},
		fields=["warehouse"],
		order_by="creation asc",
		pluck="warehouse",
	)
	company_warehouses = set(
		frappe.get_all("Warehouse", filters={"company": company, "is_group": 0}, pluck="name")
	)
	ordered = [w for w in owned if w in company_warehouses]
	fallback = default_warehouse(company)
	if fallback not in ordered:
		ordered.append(fallback)
	return ordered


def allocate(company: str, item_code: str, qty: float, supplier: str | None, used: dict) -> list[tuple]:
	"""Split ``qty`` across the warehouses that hold it. ``used`` tracks quantity already taken
	by earlier lines of the same sale so two lines never sell the same stock twice."""
	item_name = frappe.get_cached_value("Item", item_code, "item_name")
	remaining = flt(qty)
	parts = []
	for warehouse in _sale_sources(company, item_code, supplier):
		key = (item_code, warehouse)
		free = flt(_available(item_code, warehouse) - used.get(key, 0))
		if free <= 0:
			continue
		take = min(free, remaining)
		parts.append((warehouse, take))
		used[key] = used.get(key, 0) + take
		remaining = flt(remaining - take, 6)
		if remaining <= 0:
			return parts
	frappe.throw(_("Not enough stock of {0} to complete this sale.").format(item_name or item_code))


def quick_sale(
	company: str,
	customer: str | None,
	lines,
	posting_date=None,
	post_invoice: bool = True,
	paid_to: str | None = None,
) -> dict:
	customer = customer or settings(company).walk_in_customer
	if not customer:
		frappe.throw(_("Choose a customer, or set a walk-in customer in Setup."))
	if not frappe.db.exists("Customer", customer):
		frappe.throw(_("Unknown customer {0}.").format(customer))

	prepared = []
	for line in _lines(lines):
		qty = quantity_from_amount(line)
		if qty <= 0:
			continue
		if flt(line.get("rate")) < 0:
			frappe.throw(_("Rate cannot be negative."))
		if not flt(line.get("rate")):
			frappe.throw(_("Enter a rate for {0}; it would be sold for nothing.").format(line.item_code))
		_check_item(line.item_code)
		prepared.append((line, qty))
	if not prepared:
		frappe.throw(_("Add at least one item with a quantity."))

	doctype = "Sales Invoice" if post_invoice else "Delivery Note"
	doc = _base_doc(doctype, company, posting_date, "customer", customer)
	if post_invoice:
		doc.update_stock = 1

	used = {}
	for line, qty in prepared:
		rate = flt(line.get("rate"))
		discount = discount_percent(qty, rate, line.get("discount_amount"))
		for warehouse, part_qty in allocate(company, line.item_code, qty, line.get("supplier"), used):
			doc.append(
				"items",
				{
					"item_code": line.item_code,
					"qty": part_qty,
					"price_list_rate": rate,
					"discount_percentage": discount,
					"rate": flt(rate * (1 - discount / 100), 6),
					"warehouse": warehouse,
				},
			)

	doc.insert()
	doc.submit()

	payment = None
	if post_invoice and paid_to:
		doc.reload()
		if flt(doc.outstanding_amount) > 0:
			payment = make_payment(
				company,
				"Customer",
				customer,
				doc.outstanding_amount,
				paid_to,
				doc.posting_date,
				doc.name,
				doc.name,
			)

	return {"doctype": doctype, "name": doc.name, "grand_total": doc.grand_total, "payment": payment}
