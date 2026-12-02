"""Company-level account and warehouse lookups used by every Trader Desk service."""

import frappe
from frappe import _

STOCK_EXPENSE_TYPES = (
	"Cost of Goods Sold",
	"Stock Adjustment",
	"Expenses Included In Valuation",
	"Expenses Included In Asset Valuation",
	"Depreciation",
	"Round Off",
)


COMPANY_DEFAULTS = {
	"supplier_ownership": 0,
	"walk_in_customer": None,
	"default_cash_account": None,
	"default_warehouse": None,
	"supplier_stock_parent": None,
}


def site_settings():
	return frappe.get_cached_doc("Trader Desk Settings")


def settings(company: str):
	"""This company's Trader Desk options (defaults when it has never been set up)."""
	if frappe.db.exists("Trader Desk Company Settings", company):
		return frappe.get_cached_doc("Trader Desk Company Settings", company)
	return frappe._dict(COMPANY_DEFAULTS, company=company)


def resolve_company(company: str | None = None) -> str:
	company = (
		company
		or site_settings().company
		or frappe.defaults.get_user_default("Company")
		or frappe.db.get_single_value("Global Defaults", "default_company")
	)
	if not company:
		frappe.throw(_("Set a company in Trader Desk settings first."))
	return company


def company_value(company: str, field: str):
	return frappe.get_cached_value("Company", company, field)


def cost_center(company: str) -> str:
	return company_value(company, "cost_center")


def cash_accounts(company: str) -> list[dict]:
	return frappe.get_all(
		"Account",
		filters={"company": company, "is_group": 0, "disabled": 0, "account_type": ["in", ["Cash", "Bank"]]},
		fields=["name", "account_name", "account_type"],
		order_by="account_type desc, account_name asc",
	)


def expense_accounts(company: str) -> list[dict]:
	return frappe.get_all(
		"Account",
		filters={
			"company": company,
			"is_group": 0,
			"disabled": 0,
			"root_type": "Expense",
			"account_type": ["not in", STOCK_EXPENSE_TYPES],
		},
		fields=["name", "account_name"],
		order_by="account_name asc",
	)


def validate_cash_account(company: str, account: str) -> str:
	if not account:
		frappe.throw(_("Choose the cash or bank account."))
	row = frappe.db.get_value("Account", account, ["company", "account_type", "is_group"], as_dict=True)
	if not row or row.company != company or row.is_group or row.account_type not in ("Cash", "Bank"):
		frappe.throw(_("{0} is not a cash or bank account of {1}.").format(account, company))
	return account


def _find_account(company: str, account_name: str) -> str | None:
	return frappe.db.get_value("Account", {"company": company, "account_name": account_name, "is_group": 0})


def _root_group(company: str, root_type: str) -> str:
	parent = frappe.db.get_value(
		"Account",
		{"company": company, "root_type": root_type, "is_group": 1},
		"name",
		order_by="lft asc",
	)
	if not parent:
		frappe.throw(_("{0} has no {1} account group.").format(company, root_type))
	return parent


def _group(company: str, account_name: str, root_type: str) -> str:
	return frappe.db.get_value(
		"Account", {"company": company, "account_name": account_name, "is_group": 1}
	) or _root_group(company, root_type)


def ensure_account(
	company: str, account_name: str, root_type: str, parent: str | None = None, **extra
) -> str:
	existing = _find_account(company, account_name)
	if existing:
		return existing
	account = frappe.get_doc(
		{
			"doctype": "Account",
			"account_name": account_name,
			"company": company,
			"parent_account": parent or _root_group(company, root_type),
			"is_group": 0,
			**extra,
		}
	)
	account.flags.ignore_permissions = True
	account.insert()
	return account.name


def salary_account(company: str) -> str:
	return _find_account(company, "Salary") or ensure_account(
		company, "Salary", "Expense", _group(company, "Indirect Expenses", "Expense")
	)


def employee_advances_account(company: str) -> str:
	return ensure_account(
		company,
		"Employee Advances",
		"Asset",
		_group(company, "Loans and Advances (Assets)", "Asset"),
		account_type="Payable",
	)


def drawings_account(company: str) -> str:
	return ensure_account(company, "Owner Drawings", "Equity")


def temporary_opening_account(company: str) -> str:
	account = frappe.db.get_value(
		"Account", {"company": company, "account_type": "Temporary", "is_group": 0}
	) or _find_account(company, "Temporary Opening")
	return account or ensure_account(company, "Temporary Opening", "Asset", account_type="Temporary")


def default_warehouse(company: str) -> str:
	configured = settings(company).default_warehouse
	if configured and frappe.db.get_value("Warehouse", configured, "company") == company:
		return configured
	warehouse = frappe.db.get_value(
		"Warehouse",
		{"company": company, "is_group": 0, "disabled": 0, "warehouse_name": "Stores"},
	) or frappe.db.get_value(
		"Warehouse",
		{"company": company, "is_group": 0, "disabled": 0, "trader_supplier": ["is", "not set"]},
		order_by="creation asc",
	)
	if not warehouse:
		frappe.throw(_("{0} has no warehouse to keep stock in.").format(company))
	return warehouse


def supplier_stock_parent(company: str) -> str:
	abbr = company_value(company, "abbr")
	name = f"Supplier Stock - {abbr}"
	if frappe.db.exists("Warehouse", name):
		return name
	parent = frappe.db.get_value("Warehouse", {"company": company, "is_group": 1}, order_by="lft asc")
	group = frappe.get_doc(
		{
			"doctype": "Warehouse",
			"warehouse_name": "Supplier Stock",
			"company": company,
			"is_group": 1,
			"parent_warehouse": parent,
		}
	)
	group.flags.ignore_permissions = True
	group.insert()
	return group.name


def supplier_warehouse(company: str, supplier: str) -> str:
	"""The warehouse holding a supplier's own stock, created on first use."""
	existing = frappe.db.get_value(
		"Warehouse", {"company": company, "trader_supplier": supplier, "is_group": 0}
	)
	if existing:
		return existing
	supplier_name = frappe.db.get_value("Supplier", supplier, "supplier_name") or supplier
	warehouse = frappe.get_doc(
		{
			"doctype": "Warehouse",
			"warehouse_name": _unique_warehouse_name(company, supplier_name),
			"company": company,
			"parent_warehouse": supplier_stock_parent(company),
			"trader_supplier": supplier,
		}
	)
	warehouse.flags.ignore_permissions = True
	warehouse.insert()
	return warehouse.name


def _unique_warehouse_name(company: str, base: str) -> str:
	abbr = company_value(company, "abbr")
	candidate, counter = base, 1
	while frappe.db.exists("Warehouse", f"{candidate} - {abbr}"):
		counter += 1
		candidate = f"{base} ({counter})"
	return candidate


def purchase_warehouse(company: str, supplier: str) -> str:
	if settings(company).supplier_ownership:
		return supplier_warehouse(company, supplier)
	return default_warehouse(company)
