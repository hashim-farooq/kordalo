"""Expenses, owner drawings, daily wages, salary advances and opening balances, all posted as
submitted Journal Entries."""

import frappe
from frappe import _
from frappe.utils import flt, getdate

from kordalo.accounts.party import get_party_account
from trader_desk.ledger import (
	cost_center,
	drawings_account,
	employee_advances_account,
	salary_account,
	temporary_opening_account,
	validate_cash_account,
)

ENTRY_TYPES = ("Expense", "Owner Drawing")


def post_journal(company: str, posting_date, remark: str, lines: list[dict], is_opening: bool = False) -> str:
	lines = [line for line in lines if flt(line.get("debit")) or flt(line.get("credit"))]
	if not lines:
		frappe.throw(_("Nothing to post: all amounts are zero."))
	debit = flt(sum(flt(line.get("debit")) for line in lines), 2)
	credit = flt(sum(flt(line.get("credit")) for line in lines), 2)
	if debit != credit:
		frappe.throw(_("The entry is not balanced."))

	center = cost_center(company)
	entry = frappe.new_doc("Journal Entry")
	entry.update(
		{
			"voucher_type": "Opening Entry" if is_opening else "Journal Entry",
			"company": company,
			"posting_date": getdate(posting_date),
			"user_remark": remark,
			"is_opening": "Yes" if is_opening else "No",
		}
	)
	for line in lines:
		entry.append(
			"accounts",
			{
				"account": line["account"],
				"party_type": line.get("party_type"),
				"party": line.get("party"),
				"debit_in_account_currency": flt(line.get("debit")),
				"credit_in_account_currency": flt(line.get("credit")),
				"cost_center": center,
				"user_remark": line.get("remark"),
			},
		)
	entry.insert()
	entry.submit()
	return entry.name


def add_cash_entry(
	company: str,
	entry_type: str,
	amount: float,
	cash_account: str,
	account: str | None = None,
	posting_date=None,
	memo: str | None = None,
) -> str:
	if entry_type not in ENTRY_TYPES:
		frappe.throw(_("Unknown entry type {0}.").format(entry_type))
	amount = flt(amount, 2)
	if amount <= 0:
		frappe.throw(_("Enter an amount greater than zero."))
	validate_cash_account(company, cash_account)

	if entry_type == "Owner Drawing":
		account = drawings_account(company)
	else:
		row = (
			frappe.db.get_value("Account", account, ["company", "root_type", "is_group"], as_dict=True)
			if account
			else None
		)
		if not row or row.company != company or row.root_type != "Expense" or row.is_group:
			frappe.throw(_("Choose an expense account of {0}.").format(company))

	posting_date = getdate(posting_date)
	remark = memo or entry_type
	journal = post_journal(
		company,
		posting_date,
		remark,
		[
			{"account": account, "debit": amount, "remark": remark},
			{"account": cash_account, "credit": amount, "remark": remark},
		],
	)
	frappe.get_doc(
		{
			"doctype": "Trader Cash Entry",
			"company": company,
			"posting_date": posting_date,
			"entry_type": entry_type,
			"account": account,
			"amount": amount,
			"cash_account": cash_account,
			"memo": memo,
			"journal_entry": journal,
		}
	).insert()
	return journal


def outstanding_advances(employees: list[str]) -> dict[str, float]:
	if not employees:
		return {}
	given = dict(
		frappe.get_all(
			"Trader Salary Advance",
			filters={"employee": ["in", employees]},
			fields=["employee", {"SUM": "amount", "as": "total"}],
			group_by="employee",
			as_list=True,
		)
	)
	recovered = dict(
		frappe.get_all(
			"Trader Wage Payment",
			filters={"employee": ["in", employees]},
			fields=["employee", {"SUM": "advance_recovered", "as": "total"}],
			group_by="employee",
			as_list=True,
		)
	)
	return {e: flt(flt(given.get(e)) - flt(recovered.get(e)), 2) for e in employees}


def paid_employees(employees: list[str], posting_date) -> set[str]:
	if not employees:
		return set()
	return set(
		frappe.get_all(
			"Trader Wage Payment",
			filters={"employee": ["in", employees], "posting_date": getdate(posting_date)},
			pluck="employee",
		)
	)


def _employee(company: str, employee: str):
	row = frappe.db.get_value("Employee", employee, ["name", "employee_name", "company"], as_dict=True)
	if not row:
		frappe.throw(_("Unknown employee."))
	if row.company and row.company != company:
		frappe.throw(_("{0} belongs to another company.").format(row.employee_name))
	return row


def give_advance(
	company: str, employee: str, amount: float, cash_account: str, posting_date=None, memo: str | None = None
) -> str:
	amount = flt(amount, 2)
	if amount <= 0:
		frappe.throw(_("Enter an amount greater than zero."))
	validate_cash_account(company, cash_account)
	row = _employee(company, employee)
	posting_date = getdate(posting_date)
	remark = memo or _("Salary advance — {0}").format(row.employee_name)
	journal = post_journal(
		company,
		posting_date,
		remark,
		[
			{
				"account": employee_advances_account(company),
				"party_type": "Employee",
				"party": employee,
				"debit": amount,
				"remark": remark,
			},
			{"account": cash_account, "credit": amount, "remark": remark},
		],
	)
	frappe.get_doc(
		{
			"doctype": "Trader Salary Advance",
			"company": company,
			"employee": employee,
			"posting_date": posting_date,
			"amount": amount,
			"cash_account": cash_account,
			"memo": memo,
			"journal_entry": journal,
		}
	).insert()
	return journal


def pay_wages(company: str, rows, cash_account: str, posting_date=None) -> str:
	"""Pay a day's wages for several employees in one journal entry, deducting advances."""
	if isinstance(rows, str):
		rows = frappe.parse_json(rows)
	rows = [frappe._dict(r) for r in (rows or []) if flt(r.get("gross")) > 0]
	if not rows:
		frappe.throw(_("Enter a wage for at least one employee."))
	validate_cash_account(company, cash_account)
	posting_date = getdate(posting_date)

	employees = [r.employee for r in rows]
	if len(set(employees)) != len(employees):
		frappe.throw(_("Each employee can be paid only once per day."))
	already = paid_employees(employees, posting_date)
	advances = outstanding_advances(employees)

	prepared = []
	for r in rows:
		row = _employee(company, r.employee)
		if r.employee in already:
			frappe.throw(_("{0} has already been paid for {1}.").format(row.employee_name, posting_date))
		gross = flt(r.gross, 2)
		recovery = flt(min(max(flt(r.get("advance_recovery")), 0), advances.get(r.employee, 0), gross), 2)
		prepared.append((row, gross, recovery, flt(gross - recovery, 2)))

	remark = _("Daily wages {0}").format(posting_date)
	salary = salary_account(company)
	advance_account = employee_advances_account(company)
	lines = []
	for row, gross, recovery, _net in prepared:
		lines.append({"account": salary, "debit": gross, "remark": row.employee_name})
		if recovery:
			lines.append(
				{
					"account": advance_account,
					"party_type": "Employee",
					"party": row.name,
					"credit": recovery,
					"remark": row.employee_name,
				}
			)
	lines.append({"account": cash_account, "credit": flt(sum(p[3] for p in prepared), 2), "remark": remark})
	journal = post_journal(company, posting_date, remark, lines)

	for row, gross, recovery, net in prepared:
		frappe.get_doc(
			{
				"doctype": "Trader Wage Payment",
				"company": company,
				"employee": row.name,
				"posting_date": posting_date,
				"gross": gross,
				"advance_recovered": recovery,
				"net": net,
				"cash_account": cash_account,
				"journal_entry": journal,
			}
		).insert()
	return journal


def post_opening_balances(company: str, party_type: str, rows, posting_date=None) -> str:
	"""Positive amount: you owe the supplier / the customer owes you. Negative: an advance."""
	if party_type not in ("Supplier", "Customer"):
		frappe.throw(_("Opening balances are for suppliers or customers."))
	if isinstance(rows, str):
		rows = frappe.parse_json(rows)
	rows = [frappe._dict(r) for r in (rows or []) if r.get("party") and flt(r.get("amount"))]
	if not rows:
		frappe.throw(_("Nothing to post: all amounts are zero."))

	opening = temporary_opening_account(company)
	lines, total = [], 0.0
	for r in rows:
		amount = flt(r.amount, 2)
		party_account = get_party_account(party_type, r.party, company)
		# Supplier balance sits on the credit side, customer balance on the debit side.
		owed_side = "credit" if party_type == "Supplier" else "debit"
		other_side = "debit" if owed_side == "credit" else "credit"
		side = owed_side if amount > 0 else other_side
		lines.append(
			{"account": party_account, "party_type": party_type, "party": r.party, side: abs(amount)}
		)
		total += amount if party_type == "Customer" else -amount
	total = flt(total, 2)
	if total:
		lines.append({"account": opening, "credit" if total > 0 else "debit": abs(total)})
	return post_journal(company, posting_date, _("Opening balances"), lines, is_opening=True)


TRADER_RECORDS = ("Trader Cash Entry", "Trader Wage Payment", "Trader Salary Advance")


def forget_cancelled_journal(doc, method=None) -> None:
	"""A cancelled Journal Entry takes its Trader Desk expense, wage or advance record with it."""
	for doctype in TRADER_RECORDS:
		for name in frappe.get_all(doctype, filters={"journal_entry": doc.name}, pluck="name"):
			frappe.delete_doc(doctype, name, ignore_permissions=True, force=True)
