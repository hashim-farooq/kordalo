"""Read-only figures for the Trader Desk tabs, computed from the stock and general ledgers."""

import frappe
from frappe import _
from frappe.utils import flt, getdate

from trader_desk.ledger import cash_accounts
from trader_desk.opening_stock import selling_price_list

GROUPINGS = {
	"supplier_item": ("supplier", "item_code"),
	"supplier": ("supplier",),
	"item": ("item_code",),
}

SOLD = ("Sales Invoice", "Delivery Note", "POS Invoice")
RECEIVED = ("Purchase Invoice", "Purchase Receipt")
RECEIPT_PURPOSES = ("Material Receipt", "Manufacture", "Repack")


def stock_profit(company: str, from_date, to_date, group_by: str = "supplier_item") -> list[dict]:
	"""Opening, received, sold, loss and closing stock with value at cost, value at selling price
	and gross profit for the period, by supplier (stock owner) and/or item."""
	group = GROUPINGS.get(group_by) or GROUPINGS["supplier_item"]
	from_date, to_date = getdate(from_date), getdate(to_date)
	params = {"company": company, "from": from_date, "to": to_date}
	select_keys = ", ".join(f"m.{key}" for key in group)

	movements = frappe.db.sql(
		f"""
		WITH sle AS (
			SELECT
				s.item_code, s.posting_date, s.voucher_type,
				COALESCE(w.trader_supplier, '') AS supplier,
				s.stock_value_difference AS value,
				s.qty_after_transaction - COALESCE(LAG(s.qty_after_transaction) OVER (
					PARTITION BY s.item_code, s.warehouse ORDER BY s.posting_datetime, s.creation
				), 0) AS qty,
				CASE
					WHEN s.voucher_type IN %(sold)s THEN 'sold'
					WHEN s.voucher_type IN %(received)s THEN 'received'
					WHEN s.voucher_type = 'Stock Reconciliation' THEN
						IF(sr.purpose = 'Opening Stock', 'received', 'loss')
					WHEN s.voucher_type = 'Stock Entry' THEN
						CASE
							WHEN se.purpose = 'Material Issue' THEN 'loss'
							WHEN se.purpose IN %(receipt_purposes)s THEN 'received'
							ELSE 'transfer'
						END
					ELSE 'other'
				END AS kind
			FROM `tabStock Ledger Entry` s
			JOIN `tabWarehouse` w ON w.name = s.warehouse
			LEFT JOIN `tabStock Reconciliation` sr
				ON s.voucher_type = 'Stock Reconciliation' AND sr.name = s.voucher_no
			LEFT JOIN `tabStock Entry` se
				ON s.voucher_type = 'Stock Entry' AND se.name = s.voucher_no
			WHERE s.company = %(company)s AND s.is_cancelled = 0 AND s.posting_date <= %(to)s
		)
		SELECT {select_keys},
			SUM(IF(m.posting_date < %(from)s, m.qty, 0)) AS opening_qty,
			SUM(IF(m.posting_date < %(from)s, m.value, 0)) AS opening_value,
			SUM(IF(m.posting_date >= %(from)s AND m.kind = 'received', m.qty, 0)) AS received_qty,
			SUM(IF(m.posting_date >= %(from)s AND m.kind = 'received', m.value, 0)) AS received_value,
			-SUM(IF(m.posting_date >= %(from)s AND m.kind = 'sold', m.qty, 0)) AS sold_qty,
			-SUM(IF(m.posting_date >= %(from)s AND m.kind = 'sold', m.value, 0)) AS cogs,
			-SUM(IF(m.posting_date >= %(from)s AND m.kind = 'loss', m.qty, 0)) AS loss_qty,
			-SUM(IF(m.posting_date >= %(from)s AND m.kind = 'loss', m.value, 0)) AS loss_value,
			SUM(m.qty) AS closing_qty,
			SUM(m.value) AS closing_value
		FROM sle m
		GROUP BY {select_keys}
		""",
		{**params, "sold": SOLD, "received": RECEIVED, "receipt_purposes": RECEIPT_PURPOSES},
		as_dict=True,
	)

	sales_keys = ", ".join(
		"COALESCE(w.trader_supplier, '') AS supplier" if key == "supplier" else "i.item_code" for key in group
	)
	sales_group = ", ".join(
		"COALESCE(w.trader_supplier, '')" if key == "supplier" else "i.item_code" for key in group
	)
	sales = frappe.db.sql(
		f"""
		SELECT {sales_keys}, SUM(i.base_net_amount) AS sales
		FROM `tabSales Invoice Item` i
		JOIN `tabSales Invoice` inv ON inv.name = i.parent
		LEFT JOIN `tabWarehouse` w ON w.name = i.warehouse
		WHERE inv.docstatus = 1 AND inv.company = %(company)s
			AND inv.posting_date BETWEEN %(from)s AND %(to)s
		GROUP BY {sales_group}
		""",
		params,
		as_dict=True,
	)

	def key_of(row):
		return tuple(row.get(k) or "" for k in group)

	rows = {key_of(r): r for r in movements}
	for sale in sales:
		row = rows.setdefault(key_of(sale), frappe._dict({k: sale.get(k) for k in group}))
		row.sales = flt(row.get("sales")) + flt(sale.sales)

	item_codes = {r.get("item_code") for r in rows.values() if r.get("item_code")}
	items = {}
	prices = {}
	if item_codes:
		items = {
			i.name: i
			for i in frappe.get_all(
				"Item", filters={"name": ["in", list(item_codes)]}, fields=["name", "item_name"]
			)
		}
		prices = dict(
			frappe.get_all(
				"Item Price",
				filters={"item_code": ["in", list(item_codes)], "price_list": selling_price_list()},
				fields=["item_code", "price_list_rate"],
				as_list=True,
			)
		)
	suppliers = {
		s.name: s.supplier_name
		for s in frappe.get_all(
			"Supplier",
			filters={"name": ["in", [r.get("supplier") for r in rows.values() if r.get("supplier")] or [""]]},
			fields=["name", "supplier_name"],
		)
	}

	result = []
	for row in rows.values():
		closing_qty = flt(row.get("closing_qty"), 4)
		closing_value = flt(row.get("closing_value"), 2)
		sales_total = flt(row.get("sales"), 2)
		cogs = flt(row.get("cogs"), 2)
		profit = flt(sales_total - cogs, 2)
		item_code = row.get("item_code")
		supplier = row.get("supplier")
		result.append(
			{
				"supplier": supplier or None,
				"supplier_name": (suppliers.get(supplier, supplier) if supplier else _("Not assigned"))
				if "supplier" in group
				else None,
				"item_code": item_code,
				"item_name": items[item_code].item_name if item_code in items else item_code,
				"opening_qty": flt(row.get("opening_qty"), 4),
				"opening_value": flt(row.get("opening_value"), 2),
				"received_qty": flt(row.get("received_qty"), 4),
				"received_value": flt(row.get("received_value"), 2),
				"sold_qty": flt(row.get("sold_qty"), 4),
				"sales": sales_total,
				"cogs": cogs,
				"loss_qty": flt(row.get("loss_qty"), 4),
				"loss_value": flt(row.get("loss_value"), 2),
				"closing_qty": closing_qty,
				"closing_value": closing_value,
				"average_cost": flt(closing_value / closing_qty, 4) if closing_qty > 0 else 0.0,
				"closing_sale_value": flt(closing_qty * flt(prices.get(item_code)), 2) if item_code else None,
				"profit": profit,
				"margin": flt(profit / sales_total * 100, 2) if sales_total > 0 else 0.0,
			}
		)
	result.sort(key=lambda r: ((r["supplier_name"] or "").lower(), (r["item_name"] or "").lower()))
	return result


def stock_profit_totals(rows: list[dict]) -> dict:
	totals = {
		column: flt(sum(flt(r.get(column)) for r in rows), 2)
		for column in (
			"opening_value",
			"received_value",
			"sales",
			"cogs",
			"loss_value",
			"closing_value",
			"closing_sale_value",
			"profit",
		)
	}
	totals["margin"] = flt(totals["profit"] / totals["sales"] * 100, 2) if totals["sales"] > 0 else 0.0
	return totals


def _status(closing: float, suppliers: bool) -> str:
	if abs(closing) < 0.005:
		return "settled"
	if closing < 0:
		return "advance"
	return "payable" if suppliers else "receivable"


def partner_balances(company: str, from_date, to_date, party_type: str = "Supplier") -> list[dict]:
	if party_type not in ("Supplier", "Customer"):
		frappe.throw(_("Balances are for suppliers or customers."))
	suppliers = party_type == "Supplier"
	sign = -1 if suppliers else 1
	rows = frappe.db.sql(
		"""
		SELECT party,
			SUM(IF(posting_date < %(from)s, debit - credit, 0)) AS opening,
			SUM(IF(posting_date >= %(from)s, debit, 0)) AS period_debit,
			SUM(IF(posting_date >= %(from)s, credit, 0)) AS period_credit,
			SUM(debit - credit) AS closing
		FROM `tabGL Entry`
		WHERE company = %(company)s AND party_type = %(party_type)s AND is_cancelled = 0
			AND posting_date <= %(to)s AND IFNULL(party, '') != ''
		GROUP BY party
		""",
		{"company": company, "party_type": party_type, "from": getdate(from_date), "to": getdate(to_date)},
		as_dict=True,
	)
	name_field = "supplier_name" if suppliers else "customer_name"
	names = dict(
		frappe.get_all(
			party_type,
			filters={"name": ["in", [r.party for r in rows] or [""]]},
			fields=["name", name_field],
			as_list=True,
		)
	)
	result = []
	for r in rows:
		closing = flt(sign * flt(r.closing), 2)
		result.append(
			{
				"party": r.party,
				"party_name": names.get(r.party, r.party),
				"opening": flt(sign * flt(r.opening), 2),
				"increases": flt(r.period_credit if suppliers else r.period_debit, 2),
				"decreases": flt(r.period_debit if suppliers else r.period_credit, 2),
				"closing": closing,
				"status": _status(closing, suppliers),
			}
		)
	result.sort(key=lambda r: (r["party_name"] or "").lower())
	return result


def today(company: str, date=None) -> dict:
	date = getdate(date)
	totals = stock_profit_totals(stock_profit(company, date, date, "item"))
	cash = [a.name for a in cash_accounts(company)]

	def gl_sum(condition: str, values: dict) -> float:
		return flt(
			frappe.db.sql(
				f"""
				SELECT SUM(debit - credit) FROM `tabGL Entry`
				WHERE company = %(company)s AND is_cancelled = 0 AND posting_date <= %(date)s AND {condition}
				""",
				{"company": company, "date": date, **values},
			)[0][0],
			2,
		)

	return {
		"sales": totals["sales"],
		"cogs": totals["cogs"],
		"gross_profit": totals["profit"],
		"margin": totals["margin"],
		"cash": gl_sum("account IN %(accounts)s", {"accounts": cash}) if cash else 0.0,
		"payable": flt(-gl_sum("party_type = 'Supplier'", {})) + 0.0,
		"receivable": gl_sum("party_type = 'Customer'", {}),
	}


def trade_register(company: str, from_date, to_date, limit: int = 50) -> list[dict]:
	rows = []
	for doctype, party_field, kind in (
		("Sales Invoice", "customer_name", "Sale"),
		("Delivery Note", "customer_name", "Sale (no invoice)"),
		("Purchase Invoice", "supplier_name", "Purchase"),
		("Purchase Receipt", "supplier_name", "Purchase (no bill)"),
	):
		for doc in frappe.get_all(
			doctype,
			filters={
				"company": company,
				"docstatus": 1,
				"posting_date": ["between", [getdate(from_date), getdate(to_date)]],
			},
			fields=["name", "posting_date", f"{party_field} as party", "grand_total", "creation"],
			order_by="creation desc",
			limit=limit,
		):
			rows.append({**doc, "doctype": doctype, "type": _(kind)})
	rows.sort(key=lambda r: r["creation"], reverse=True)
	for r in rows:
		r.pop("creation", None)
	return rows[:limit]
