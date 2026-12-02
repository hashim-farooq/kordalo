"""Supplier payments and customer receipts that settle the oldest open invoices first."""

import frappe
from frappe import _
from frappe.utils import flt, getdate

from kordalo.accounts.party import get_party_account
from trader_desk.ledger import validate_cash_account

INVOICE_DOCTYPE = {"Supplier": "Purchase Invoice", "Customer": "Sales Invoice"}
PARTY_FIELD = {"Supplier": "supplier", "Customer": "customer"}


def open_invoices(company: str, party_type: str, party: str) -> list[dict]:
	doctype = INVOICE_DOCTYPE[party_type]
	return frappe.get_all(
		doctype,
		filters={
			"company": company,
			PARTY_FIELD[party_type]: party,
			"docstatus": 1,
			"outstanding_amount": [">", 0],
		},
		fields=["name", "grand_total", "rounded_total", "outstanding_amount", "posting_date"],
		order_by="posting_date asc, creation asc",
	)


def make_payment(
	company: str,
	party_type: str,
	party: str,
	amount: float,
	cash_account: str,
	posting_date=None,
	remarks: str | None = None,
	against: str | None = None,
) -> str:
	"""Submit a Payment Entry for ``amount`` and allocate it to open invoices, ``against`` first.

	Any amount left after every open invoice is settled stays on the party as an advance.
	"""
	if party_type not in INVOICE_DOCTYPE:
		frappe.throw(_("Payments are only for suppliers or customers."))
	amount = flt(amount, 2)
	if amount <= 0:
		frappe.throw(_("Enter an amount greater than zero."))
	validate_cash_account(company, cash_account)
	posting_date = getdate(posting_date)

	party_account = get_party_account(party_type, party, company)
	is_pay = party_type == "Supplier"

	payment = frappe.new_doc("Payment Entry")
	payment.update(
		{
			"payment_type": "Pay" if is_pay else "Receive",
			"company": company,
			"posting_date": posting_date,
			"party_type": party_type,
			"party": party,
			"paid_from": cash_account if is_pay else party_account,
			"paid_to": party_account if is_pay else cash_account,
			"paid_amount": amount,
			"received_amount": amount,
			"source_exchange_rate": 1,
			"target_exchange_rate": 1,
			"reference_no": remarks or _("Trader Desk"),
			"reference_date": posting_date,
			"remarks": remarks,
		}
	)

	invoices = open_invoices(company, party_type, party)
	if against:
		invoices.sort(key=lambda row: row.name != against)

	remaining = amount
	for invoice in invoices:
		if remaining <= 0:
			break
		allocated = min(remaining, flt(invoice.outstanding_amount))
		payment.append(
			"references",
			{
				"reference_doctype": INVOICE_DOCTYPE[party_type],
				"reference_name": invoice.name,
				"total_amount": flt(invoice.rounded_total) or flt(invoice.grand_total),
				"outstanding_amount": flt(invoice.outstanding_amount),
				"allocated_amount": allocated,
			},
		)
		remaining = flt(remaining - allocated, 2)

	payment.setup_party_account_field()
	payment.set_missing_values()
	payment.set_amounts()
	payment.insert()
	payment.submit()
	return payment.name
