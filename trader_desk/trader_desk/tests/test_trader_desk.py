from typing import ClassVar

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, flt, getdate, today

from trader_desk import journal, ledger, opening_stock, reports, trade
from trader_desk.payments import make_payment

COMPANY = "_TD Trader Co"


def ensure_company() -> str:
	if not frappe.db.exists("Company", COMPANY):
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": COMPANY,
				"abbr": "TDT",
				"default_currency": "INR",
				"country": "India",
				"create_chart_of_accounts_based_on": "Standard Template",
				"chart_of_accounts": "Standard",
				"enable_perpetual_inventory": 1,
			}
		).insert()
	year = getdate(today()).year
	if not frappe.db.exists("Fiscal Year", {"year_start_date": f"{year}-01-01"}):
		frappe.get_doc(
			{
				"doctype": "Fiscal Year",
				"year": str(year),
				"year_start_date": f"{year}-01-01",
				"year_end_date": f"{year}-12-31",
			}
		).insert()
	return COMPANY


def leaf(doctype: str) -> str:
	return frappe.db.get_value(doctype, {"is_group": 0}, "name", order_by="lft asc")


def make_item(label: str) -> str:
	code = f"_TD {label} {frappe.generate_hash(length=6)}"
	frappe.get_doc(
		{
			"doctype": "Item",
			"item_code": code,
			"item_name": code,
			"item_group": leaf("Item Group"),
			"stock_uom": "Nos",
			"is_stock_item": 1,
			"valuation_method": "Moving Average",
		}
	).insert()
	return code


def make_supplier(label: str) -> str:
	return (
		frappe.get_doc(
			{
				"doctype": "Supplier",
				"supplier_name": f"_TD {label} {frappe.generate_hash(length=6)}",
				"supplier_group": leaf("Supplier Group"),
			}
		)
		.insert()
		.name
	)


def make_customer(label: str) -> str:
	return (
		frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": f"_TD {label} {frappe.generate_hash(length=6)}",
				"customer_group": leaf("Customer Group"),
				"territory": leaf("Territory"),
			}
		)
		.insert()
		.name
	)


def make_employee(label: str) -> str:
	return (
		frappe.get_doc(
			{
				"doctype": "Employee",
				"first_name": f"_TD {label} {frappe.generate_hash(length=6)}",
				"gender": frappe.db.get_value("Gender", {}, "name") or "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": "2020-01-01",
				"company": COMPANY,
				"status": "Active",
			}
		)
		.insert()
		.name
	)


class TraderDeskTestCase(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		ensure_company()
		cls.cash = frappe.db.get_value("Account", {"company": COMPANY, "account_type": "Cash", "is_group": 0})

	def set_ownership(self, enabled: bool, company: str = COMPANY):
		name = company
		if frappe.db.exists("Trader Desk Company Settings", name):
			settings = frappe.get_doc("Trader Desk Company Settings", name)
		else:
			settings = frappe.new_doc("Trader Desk Company Settings")
			settings.company = company
		settings.supplier_ownership = 1 if enabled else 0
		settings.default_warehouse = None
		settings.save()
		frappe.clear_document_cache("Trader Desk Company Settings", name)

	def setUp(self):
		super().setUp()
		self.set_ownership(False)

	def bin_qty(self, item, warehouse):
		return flt(frappe.db.get_value("Bin", {"item_code": item, "warehouse": warehouse}, "actual_qty"))


class TestQuickTrade(TraderDeskTestCase):
	def test_purchase_paid_now_receives_stock_and_settles_bill(self):
		item, supplier = make_item("Rice"), make_supplier("Mill")
		result = trade.quick_purchase(
			COMPANY, supplier, [{"item_code": item, "qty": 10, "rate": 50}], today(), True, self.cash
		)
		bill = frappe.get_doc("Purchase Invoice", result["name"])
		self.assertEqual(bill.docstatus, 1)
		self.assertEqual(bill.update_stock, 1)
		self.assertEqual(flt(bill.outstanding_amount), 0)
		self.assertTrue(result["payment"])
		self.assertEqual(self.bin_qty(item, ledger.default_warehouse(COMPANY)), 10)

	def test_purchase_without_bill_makes_receipt(self):
		item, supplier = make_item("Rice"), make_supplier("Mill")
		result = trade.quick_purchase(
			COMPANY, supplier, [{"item_code": item, "qty": 4, "rate": 25}], today(), False
		)
		self.assertEqual(result["doctype"], "Purchase Receipt")
		self.assertEqual(self.bin_qty(item, ledger.default_warehouse(COMPANY)), 4)

	def test_sale_by_amount_with_discount_and_credit(self):
		item, supplier, customer = make_item("Sugar"), make_supplier("Mill"), make_customer("Shop")
		trade.quick_purchase(COMPANY, supplier, [{"item_code": item, "qty": 20, "rate": 80}], today())
		result = trade.quick_sale(
			COMPANY,
			customer,
			[{"item_code": item, "rate": 100, "amount": 500, "discount_amount": 50}],
			today(),
		)
		invoice = frappe.get_doc("Sales Invoice", result["name"])
		self.assertEqual(flt(invoice.items[0].qty), 5)
		self.assertEqual(flt(invoice.net_total), 450)
		self.assertEqual(flt(invoice.outstanding_amount), flt(invoice.rounded_total or invoice.grand_total))
		self.assertEqual(self.bin_qty(item, ledger.default_warehouse(COMPANY)), 15)

	def test_sale_rejects_more_than_stock(self):
		item, supplier, customer = make_item("Oil"), make_supplier("Mill"), make_customer("Shop")
		trade.quick_purchase(COMPANY, supplier, [{"item_code": item, "qty": 2, "rate": 10}], today())
		with self.assertRaises(frappe.ValidationError):
			trade.quick_sale(COMPANY, customer, [{"item_code": item, "qty": 3, "rate": 20}], today())

	def test_supplier_ownership_keeps_stock_apart_and_sells_oldest_first(self):
		self.set_ownership(True)
		item, customer = make_item("Wheat"), make_customer("Shop")
		first, second = make_supplier("First"), make_supplier("Second")
		trade.quick_purchase(COMPANY, first, [{"item_code": item, "qty": 5, "rate": 100}], today())
		trade.quick_purchase(COMPANY, second, [{"item_code": item, "qty": 5, "rate": 120}], today())

		first_wh = ledger.supplier_warehouse(COMPANY, first)
		second_wh = ledger.supplier_warehouse(COMPANY, second)
		self.assertNotEqual(first_wh, second_wh)
		self.assertEqual(frappe.db.get_value("Warehouse", first_wh, "trader_supplier"), first)

		result = trade.quick_sale(COMPANY, customer, [{"item_code": item, "qty": 7, "rate": 150}], today())
		invoice = frappe.get_doc("Sales Invoice", result["name"])
		split = {row.warehouse: flt(row.qty) for row in invoice.items}
		self.assertEqual(split, {first_wh: 5, second_wh: 2})

		trade.quick_sale(
			COMPANY, customer, [{"item_code": item, "qty": 1, "rate": 150, "supplier": second}], today()
		)
		self.assertEqual(self.bin_qty(item, second_wh), 2)

		with self.assertRaises(frappe.ValidationError):
			trade.quick_sale(
				COMPANY, customer, [{"item_code": item, "qty": 1, "rate": 150, "supplier": first}], today()
			)

		rows = reports.stock_profit(COMPANY, today(), today(), "supplier_item")
		by_supplier = {r["supplier"]: r for r in rows if r["item_code"] == item}
		self.assertEqual(by_supplier[first]["sold_qty"], 5)
		self.assertEqual(by_supplier[first]["cogs"], 500)
		self.assertEqual(by_supplier[first]["sales"], 750)
		self.assertEqual(by_supplier[first]["profit"], 250)
		self.assertEqual(by_supplier[second]["sold_qty"], 3)
		self.assertEqual(by_supplier[second]["cogs"], 360)
		self.assertEqual(by_supplier[second]["closing_qty"], 2)
		self.assertEqual(by_supplier[second]["closing_value"], 240)


class TestStockProfitReport(TraderDeskTestCase):
	def test_weighted_average_cost_and_period_split(self):
		item, supplier, customer = make_item("Dal"), make_supplier("Mill"), make_customer("Shop")
		yesterday = add_days(today(), -1)
		trade.quick_purchase(COMPANY, supplier, [{"item_code": item, "qty": 10, "rate": 10}], yesterday)
		trade.quick_purchase(COMPANY, supplier, [{"item_code": item, "qty": 10, "rate": 20}], today())
		trade.quick_sale(COMPANY, customer, [{"item_code": item, "qty": 4, "rate": 30}], today())

		row = next(
			r for r in reports.stock_profit(COMPANY, today(), today(), "item") if r["item_code"] == item
		)
		self.assertEqual(row["opening_qty"], 10)
		self.assertEqual(row["opening_value"], 100)
		self.assertEqual(row["received_qty"], 10)
		self.assertEqual(row["received_value"], 200)
		self.assertEqual(row["sold_qty"], 4)
		self.assertEqual(row["cogs"], 60)
		self.assertEqual(row["sales"], 120)
		self.assertEqual(row["profit"], 60)
		self.assertEqual(row["closing_qty"], 16)
		self.assertEqual(row["closing_value"], 240)
		self.assertEqual(row["average_cost"], 15)

	def test_opening_stock_import_counts_as_received_and_sets_prices(self):
		self.set_ownership(True)
		item, supplier = make_item("Tea"), make_supplier("Estate")
		supplier_name = frappe.db.get_value("Supplier", supplier, "supplier_name")
		content = (
			"Supplier,Item,Opening Qty,Opening Cost / Unit,Opening Selling Price / Unit\n"
			f"{supplier_name},{item},12,40,55\n"
			"Nobody,Nothing,1,1,1\n"
		)
		result = opening_stock.import_opening_stock(COMPANY, content, today(), update_prices=True)
		self.assertEqual(result["rows"], 1)
		self.assertEqual(result["unknown_items"], ["Nothing"])

		warehouse = ledger.supplier_warehouse(COMPANY, supplier)
		self.assertEqual(self.bin_qty(item, warehouse), 12)
		row = next(
			r
			for r in reports.stock_profit(COMPANY, today(), today(), "supplier_item")
			if r["item_code"] == item
		)
		self.assertEqual(row["received_qty"], 12)
		self.assertEqual(row["closing_value"], 480)
		self.assertEqual(row["closing_sale_value"], 660)

	def test_opening_stock_for_an_item_that_already_moved(self):
		self.set_ownership(False)
		item = make_item("Walnut")
		content = (
			"Supplier,Item,Opening Qty,Opening Cost / Unit,Opening Selling Price / Unit\n,{0},{1},40,0\n"
		)
		opening_stock.import_opening_stock(COMPANY, content.format(item, 12), today())
		again = opening_stock.import_opening_stock(COMPANY, content.format(item, 3), today())

		warehouse = ledger.default_warehouse(COMPANY)
		self.assertEqual(self.bin_qty(item, warehouse), 15)
		self.assertEqual(
			frappe.db.get_value("Stock Reconciliation", again["name"], "purpose"), "Stock Reconciliation"
		)


class TestPaymentsAndBalances(TraderDeskTestCase):
	def test_payment_settles_oldest_bills_first_and_keeps_rest_as_advance(self):
		item, supplier = make_item("Salt"), make_supplier("Mill")
		first = trade.quick_purchase(
			COMPANY, supplier, [{"item_code": item, "qty": 1, "rate": 100}], add_days(today(), -2)
		)
		second = trade.quick_purchase(
			COMPANY, supplier, [{"item_code": item, "qty": 1, "rate": 100}], add_days(today(), -1)
		)

		make_payment(COMPANY, "Supplier", supplier, 150, self.cash, today())
		self.assertEqual(flt(frappe.db.get_value("Purchase Invoice", first["name"], "outstanding_amount")), 0)
		self.assertEqual(
			flt(frappe.db.get_value("Purchase Invoice", second["name"], "outstanding_amount")), 50
		)

		make_payment(COMPANY, "Supplier", supplier, 80, self.cash, today())
		row = next(
			r
			for r in reports.partner_balances(COMPANY, today(), today(), "Supplier")
			if r["party"] == supplier
		)
		self.assertEqual(row["opening"], 200)
		self.assertEqual(row["decreases"], 230)
		self.assertEqual(row["closing"], -30)
		self.assertEqual(row["status"], "advance")

	def test_opening_balances(self):
		supplier, customer = make_supplier("Old"), make_customer("Old")
		journal.post_opening_balances(COMPANY, "Supplier", [{"party": supplier, "amount": 300}], today())
		journal.post_opening_balances(COMPANY, "Customer", [{"party": customer, "amount": -40}], today())
		suppliers = {r["party"]: r for r in reports.partner_balances(COMPANY, today(), today(), "Supplier")}
		customers = {r["party"]: r for r in reports.partner_balances(COMPANY, today(), today(), "Customer")}
		self.assertEqual(suppliers[supplier]["closing"], 300)
		self.assertEqual(suppliers[supplier]["status"], "payable")
		self.assertEqual(customers[customer]["closing"], -40)
		self.assertEqual(customers[customer]["status"], "advance")


class TestCashAndWages(TraderDeskTestCase):
	def test_expense_and_drawing_post_journals(self):
		expense = ledger.expense_accounts(COMPANY)[0].name
		entry = journal.add_cash_entry(COMPANY, "Expense", 250, self.cash, expense, today(), "Electricity")
		drawing = journal.add_cash_entry(COMPANY, "Owner Drawing", 1000, self.cash, None, today())
		self.assertEqual(frappe.db.get_value("Journal Entry", entry, "docstatus"), 1)
		accounts = frappe.get_all("Journal Entry Account", filters={"parent": drawing}, pluck="account")
		self.assertIn(ledger.drawings_account(COMPANY), accounts)
		self.assertEqual(frappe.db.count("Trader Cash Entry", {"journal_entry": ["in", [entry, drawing]]}), 2)

		frappe.get_doc("Journal Entry", entry).cancel()
		self.assertFalse(frappe.db.exists("Trader Cash Entry", {"journal_entry": entry}))
		self.assertTrue(frappe.db.exists("Trader Cash Entry", {"journal_entry": drawing}))

	def test_wages_recover_advances_and_cannot_be_paid_twice(self):
		worker, helper = make_employee("Worker"), make_employee("Helper")
		journal.give_advance(COMPANY, worker, 300, self.cash, today())
		self.assertEqual(journal.outstanding_advances([worker])[worker], 300)

		entry = journal.pay_wages(
			COMPANY,
			[
				{"employee": worker, "gross": 500, "advance_recovery": 200},
				{"employee": helper, "gross": 400, "advance_recovery": 100},
			],
			self.cash,
			today(),
		)
		lines = frappe.get_all(
			"Journal Entry Account", filters={"parent": entry}, fields=["account", "debit", "credit"]
		)
		cash_credit = sum(flt(l.credit) for l in lines if l.account == self.cash)
		self.assertEqual(cash_credit, 700)
		self.assertEqual(journal.outstanding_advances([worker])[worker], 100)
		helper_pay = frappe.get_value(
			"Trader Wage Payment", {"employee": helper}, ["advance_recovered", "net"], as_dict=True
		)
		self.assertEqual(flt(helper_pay.advance_recovered), 0)
		self.assertEqual(flt(helper_pay.net), 400)

		with self.assertRaises(frappe.ValidationError):
			journal.pay_wages(COMPANY, [{"employee": worker, "gross": 500}], self.cash, today())


class TestToday(TraderDeskTestCase):
	def test_summary_reflects_the_day(self):
		item, supplier, customer = make_item("Flour"), make_supplier("Mill"), make_customer("Shop")
		before = reports.today(COMPANY, today())
		trade.quick_purchase(COMPANY, supplier, [{"item_code": item, "qty": 10, "rate": 10}], today())
		trade.quick_sale(
			COMPANY, customer, [{"item_code": item, "qty": 5, "rate": 16}], today(), True, self.cash
		)
		after = reports.today(COMPANY, today())
		self.assertEqual(flt(after["sales"] - before["sales"], 2), 80)
		self.assertEqual(flt(after["cogs"] - before["cogs"], 2), 50)
		self.assertEqual(flt(after["payable"] - before["payable"], 2), 100)
		self.assertEqual(flt(after["cash"] - before["cash"], 2), 80)


class TestCompanySettings(TraderDeskTestCase):
	def test_each_company_has_its_own_options(self):
		second = "_TD Second Co"
		if not frappe.db.exists("Company", second):
			frappe.get_doc(
				{
					"doctype": "Company",
					"company_name": second,
					"abbr": "TDS",
					"default_currency": "INR",
					"country": "India",
					"create_chart_of_accounts_based_on": "Standard Template",
					"chart_of_accounts": "Standard",
				}
			).insert()
		self.set_ownership(True, COMPANY)
		self.set_ownership(False, second)
		self.assertEqual(ledger.settings(COMPANY).supplier_ownership, 1)
		self.assertEqual(ledger.settings(second).supplier_ownership, 0)

		supplier = make_supplier("Split")
		self.assertTrue(
			frappe.db.get_value("Warehouse", ledger.purchase_warehouse(COMPANY, supplier), "trader_supplier")
		)
		self.assertFalse(
			frappe.db.get_value("Warehouse", ledger.purchase_warehouse(second, supplier), "trader_supplier")
		)

	def test_unconfigured_company_gets_defaults(self):
		frappe.db.delete("Trader Desk Company Settings", {"company": COMPANY})
		frappe.clear_document_cache("Trader Desk Company Settings", COMPANY)
		self.assertEqual(ledger.settings(COMPANY).supplier_ownership, 0)
		self.assertIsNone(ledger.settings(COMPANY).walk_in_customer)

	def test_old_site_wide_values_move_to_the_company(self):
		from trader_desk.patches.move_settings_to_company import execute

		frappe.db.delete("Trader Desk Company Settings", {"company": COMPANY})
		customer = make_customer("Walk-in")
		frappe.db.delete("Singles", {"doctype": "Trader Desk Settings"})
		for field, value in (
			("company", COMPANY),
			("supplier_ownership", "1"),
			("walk_in_customer", customer),
		):
			frappe.db.sql(
				"INSERT INTO `tabSingles` (doctype, field, value) VALUES ('Trader Desk Settings', %s, %s)",
				(field, value),
			)
		execute()
		moved = frappe.get_doc("Trader Desk Company Settings", COMPANY)
		self.assertEqual(moved.supplier_ownership, 1)
		self.assertEqual(moved.walk_in_customer, customer)
		self.assertEqual(frappe.db.get_single_value("Trader Desk Settings", "company"), COMPANY)


def bdf_workbook(supplier: str, item: str, opening_balance: float = 0) -> bytes:
	"""A small workbook in the same layout as the BDF trading sheet."""
	import io

	from openpyxl import Workbook

	wb = Workbook()
	stock = wb.active
	stock.title = "Supplier-Item Stock"
	stock.append(["BDF — Supplier-wise & Item-wise Opening/Closing Stock"])
	stock.append(["Enter opening quantity ..."])
	stock.append(
		[
			"Supplier",
			"Item",
			"Opening Stock Qty (input)",
			"Opening Cost / Unit (input)",
			"Opening Selling Price / Unit (input)",
			"Opening Stock Cost",
		]
	)
	stock.append([supplier, item, 10, 50, 70, 500])
	stock.append([supplier, f"{item} Spare", None, None, None, 0])
	stock.append([supplier, f"{item} Loose", 2500.5, None, 0.9, 0])
	ledger_ws = wb.create_sheet("Supplier Ledger Summary")
	for _ in range(4):
		ledger_ws.append(["x"])
	ledger_ws.append(["Supplier", "Opening Balance (Rs.)", "Total Purchases (Rs.)"])
	ledger_ws.append([supplier, opening_balance or None, 0])
	entries = wb.create_sheet("Profit Entries")
	entries.append(["BDF — Profit Entry Register"])
	entries.append(["Date", "Supplier", "Item", "Opening Qty"])
	entries.append([getdate("2026-10-24"), supplier, item, 5])
	buffer = io.BytesIO()
	wb.save(buffer)
	return buffer.getvalue()


class TestWorkbookImport(TraderDeskTestCase):
	def test_preview_writes_nothing_and_import_creates_everything(self):
		import base64

		self.set_ownership(True)
		tag = frappe.generate_hash(length=6)
		supplier, item = f"_TD Vendor {tag}", f"_TD Badam {tag}"
		content = base64.b64encode(bdf_workbook(supplier, item, opening_balance=1200)).decode()

		from trader_desk import workbook_import

		preview = workbook_import.preview(content, COMPANY, "Gram")
		self.assertIn(supplier, preview["new_suppliers"])
		self.assertEqual(sorted(preview["new_items"]), sorted([item, f"{item} Spare", f"{item} Loose"]))
		self.assertEqual(preview["new_items_by_weight"], [f"{item} Loose"])
		self.assertEqual(preview["opening_stock_rows"], 1)
		self.assertEqual(preview["missing_cost"], [f"{supplier} / {item} Loose"])
		self.assertEqual(preview["opening_stock_value"], 500)
		self.assertEqual(preview["opening_balance_total"], 1200)
		self.assertEqual(preview["history_rows"], 1)
		self.assertFalse(frappe.db.exists("Supplier", {"supplier_name": supplier}))

		result = workbook_import.import_workbook(COMPANY, content, today(), unit="Gram")
		self.assertEqual(result["created_suppliers"], 1)
		self.assertEqual(result["created_items"], 3)
		self.assertEqual(result["skipped_missing_cost"], [f"{supplier} / {item} Loose"])
		self.assertEqual(frappe.db.get_value("Item", f"{item} Loose", "stock_uom"), "Gram")
		self.assertEqual(frappe.db.get_value("Item", item, "stock_uom"), "Nos")
		supplier_id = frappe.db.get_value("Supplier", {"supplier_name": supplier})
		warehouse = ledger.supplier_warehouse(COMPANY, supplier_id)
		self.assertEqual(self.bin_qty(item, warehouse), 10)
		row = next(
			r
			for r in reports.partner_balances(COMPANY, today(), today(), "Supplier")
			if r["party"] == supplier_id
		)
		self.assertEqual(row["closing"], 1200)
		self.assertEqual(flt(frappe.db.get_value("Item Price", {"item_code": item}, "price_list_rate")), 70)

		again = workbook_import.preview(content, COMPANY)
		self.assertEqual(again["new_suppliers"], [])
		self.assertEqual(again["new_items"], [])
		self.assertEqual(again["opening_stock_rows"], 0)
		self.assertEqual(again["already_stocked"], [f"{supplier} / {item}"])
		self.assertEqual(again["balances_already_posted"], [supplier])
		self.assertEqual(again["opening_balances"], 0)

		repeat = workbook_import.import_workbook(COMPANY, content, today(), unit="Gram")
		self.assertIsNone(repeat["opening_stock"])
		self.assertIsNone(repeat["opening_balances"])
		self.assertEqual(repeat["skipped_balances_already_posted"], [supplier])
		self.assertEqual(self.bin_qty(item, warehouse), 10)
		row = next(
			r
			for r in reports.partner_balances(COMPANY, today(), today(), "Supplier")
			if r["party"] == supplier_id
		)
		self.assertEqual(row["closing"], 1200)

	def test_rejects_a_file_that_is_not_a_workbook(self):
		import base64

		from trader_desk import workbook_import

		with self.assertRaises(frappe.ValidationError):
			workbook_import.preview(base64.b64encode(b"not a workbook").decode())


class TestSettingsApi(TraderDeskTestCase):
	def test_context_offers_stock_imports_to_stock_managers(self):
		from trader_desk import api

		context = api.get_context(COMPANY)
		self.assertEqual(context["settings"]["can_post_stock"], 1)
		self.assertIn("average_costing", context["settings"])


class TestAppsScreen(IntegrationTestCase):
	def test_trader_desk_tile_only_for_people_who_can_open_it(self):
		from unittest.mock import patch

		from trader_desk.install import can_use_trader_desk

		cases = {
			("Accounts User",): True,
			("Accounts Manager", "Stock User"): True,
			("System Manager",): True,
			("Sales User", "Stock User"): False,  # Cashier preset
			(): False,
		}
		for roles, expected in cases.items():
			with self.subTest(roles=roles), patch("frappe.get_roles", return_value=list(roles)):
				self.assertEqual(can_use_trader_desk(), expected)


class TestLeftColumn(IntegrationTestCase):
	"""Trader Desk sits in Kordalo's left column, only for people who can open it."""

	USERS: ClassVar[dict[str, list[str]]] = {
		"kc-td-trader@example.com": ["Accounts User", "Sales User"],
		"kc-td-cashier@example.com": ["Sales User", "Stock User"],
	}

	def tearDown(self):
		frappe.set_user("Administrator")
		for email in self.USERS:
			if frappe.db.exists("User", email):
				frappe.delete_doc("User", email, force=True)

	def make(self, email, roles):
		user = frappe.get_doc(
			{"doctype": "User", "email": email, "first_name": email.split("@")[0], "send_welcome_email": 0}
		)
		user.append_roles(*roles)
		user.insert(ignore_permissions=True)
		return user

	def visible_areas(self, email):
		from frappe.desk.doctype.dock.dock import resolve_app_dock

		frappe.set_user(email)
		try:
			return [e.get("link_to") for e in resolve_app_dock("kordalo") if not e.get("hidden")]
		finally:
			frappe.set_user("Administrator")

	def test_trader_sees_the_icon_and_cashier_does_not(self):
		from kordalo_help import desk

		desk.include_new_areas()
		trader = self.make("kc-td-trader@example.com", self.USERS["kc-td-trader@example.com"])
		cashier = self.make("kc-td-cashier@example.com", self.USERS["kc-td-cashier@example.com"])
		self.assertNotIn("Trader Desk", [r.module for r in trader.block_modules])
		self.assertIn("Trader Desk", [r.module for r in cashier.block_modules])
		self.assertIn("Trader Desk", self.visible_areas(trader.name))
		self.assertNotIn("Trader Desk", self.visible_areas(cashier.name))

		# Giving the cashier Accounts User brings the icon back.
		cashier.reload()
		cashier.append_roles("Accounts User")
		cashier.save(ignore_permissions=True)
		self.assertNotIn("Trader Desk", [r.module for r in cashier.block_modules])

	def test_existing_users_are_fixed_on_update(self):
		from trader_desk.install import MODULE, sync_all_left_columns

		cashier = self.make("kc-td-cashier@example.com", self.USERS["kc-td-cashier@example.com"])
		frappe.db.delete("Block Module", {"parent": cashier.name})
		sync_all_left_columns()
		self.assertTrue(frappe.db.exists("Block Module", {"parent": cashier.name, "module": MODULE}))


class TestInstallOrder(IntegrationTestCase):
	def test_icon_appears_when_help_saved_the_column_first(self):
		"""A new client site installs Help (which saves the column) before Trader Desk."""
		from frappe.desk.doctype.dock.dock import _save_layer, get_app_base, resolve_app_dock

		from trader_desk.install import show_in_left_column

		if "kordalo_help" not in frappe.get_installed_apps():
			self.skipTest("needs the Help app")
		rows = [
			{f: e.get(f) for f in ("link_type", "link_to", "url")}
			for e in get_app_base("kordalo")
			if e.get("link_to") != "Trader Desk"
		]
		_save_layer("kordalo", rows, user=None, require_visible=False)
		self.assertNotIn("Trader Desk", [e["link_to"] for e in resolve_app_dock("kordalo")])

		show_in_left_column()
		visible = [e["link_to"] for e in resolve_app_dock("kordalo") if not e.get("hidden")]
		self.assertIn("Trader Desk", visible)
