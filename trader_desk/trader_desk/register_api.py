"""Whitelisted endpoints behind the Stock Register page."""

import frappe
from frappe import _
from frappe.utils import getdate

from trader_desk import production, stock_count_import, stock_register
from trader_desk.api import _company

SAVE_ATTEMPTS = 5


def _read(company: str | None) -> str:
	company = _company(company)
	for doctype in ("Trader Stock Item", "Trader Stock Movement", "Trader Production Entry"):
		frappe.has_permission(doctype, "read", throw=True)
	return company


def _start_over_if_changed(action):
	"""Two people saving the same item and day at once: the slower one starts over on the newer row.

	Only for requests that do nothing but this one save, because starting over undoes the request.
	"""
	for attempt in range(1, SAVE_ATTEMPTS + 1):
		try:
			return action()
		except (frappe.DuplicateEntryError, frappe.QueryDeadlockError):
			if attempt == SAVE_ATTEMPTS:
				raise
			frappe.db.rollback()
			frappe.clear_messages()


def _values(values) -> dict:
	values = frappe.parse_json(values)
	if not isinstance(values, dict):
		frappe.throw(_("Nothing to save."))
	return values


@frappe.whitelist()
def context(company: str | None = None) -> dict:
	company = _read(company)
	return {
		"company": company,
		"items": frappe.db.count("Trader Stock Item", {"company": company}),
		"can_import": bool({"System Manager", "Accounts Manager"} & set(frappe.get_roles())),
	}


@frappe.whitelist()
def register(company: str | None = None, date: str | None = None) -> list:
	return stock_register.register(_read(company), getdate(date))


@frappe.whitelist(methods=["POST"])
def save_row(stock_item: str, values: str, date: str, company: str | None = None) -> dict:
	company, values = _read(company), _values(values)
	return _start_over_if_changed(lambda: stock_register.save_row(company, date, stock_item, values))


@frappe.whitelist()
def register_range(from_date: str, to_date: str, company: str | None = None) -> dict:
	return stock_register.register_range(_read(company), from_date, to_date)


@frappe.whitelist()
def demand(company: str | None = None, date: str | None = None) -> list:
	return stock_register.demand(_read(company), getdate(date))


@frappe.whitelist()
def purchases(from_date: str, to_date: str, company: str | None = None) -> list:
	return stock_register.purchases(_read(company), from_date, to_date)


@frappe.whitelist(methods=["POST"])
def save_purchase(stock_item: str, values: str, date: str, company: str | None = None) -> dict:
	company, values = _read(company), _values(values)
	return _start_over_if_changed(lambda: stock_register.save_purchase(company, date, stock_item, values))


@frappe.whitelist()
def items(company: str | None = None) -> list:
	return stock_register.items(_read(company))


@frappe.whitelist(methods=["POST"])
def save_item(values: str, company: str | None = None) -> str:
	return stock_register.save_item(_read(company), _values(values))


@frappe.whitelist()
def production_sheet(from_date: str, to_date: str, company: str | None = None) -> list:
	return production.production(_read(company), from_date, to_date)


@frappe.whitelist()
def packing_sheet(from_date: str, to_date: str, company: str | None = None) -> dict:
	return production.packing(_read(company), from_date, to_date)


@frappe.whitelist(methods=["POST"])
def add_standard_processes(company: str | None = None) -> int:
	return len(production.ensure_processes(_read(company)))


@frappe.whitelist(methods=["POST"])
def save_production(values: str, company: str | None = None) -> str:
	return production.save_entry(_read(company), _values(values))


@frappe.whitelist(methods=["POST"])
def delete_production(name: str, company: str | None = None) -> None:
	production.delete_entry(_read(company), name)


def _can_import() -> None:
	frappe.only_for(("System Manager", "Accounts Manager"))


@frappe.whitelist(methods=["POST"])
def preview_import(content: str, company: str | None = None) -> dict:
	"""What importing this workbook would add. Writes nothing."""
	_can_import()
	return stock_count_import.preview(_read(company), content)


@frappe.whitelist(methods=["POST"])
def run_import(content: str, company: str | None = None) -> dict:
	_can_import()
	return stock_count_import.import_workbook(_read(company), content)
