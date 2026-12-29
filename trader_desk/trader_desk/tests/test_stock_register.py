import base64
import datetime
import io
from unittest.mock import patch

import frappe
from frappe.utils import add_days, getdate, today

from trader_desk import production, register_api, stock_count_import, stock_register
from trader_desk.tests.test_trader_desk import COMPANY, TraderDeskTestCase

DAY_1, DAY_2, DAY_3 = (datetime.date(2026, 11, day) for day in (2, 3, 4))
OTHER_COMPANY = "_TD Register Co"
REGISTER_DOCTYPES = (
	"Trader Stock Movement",
	"Trader Stock Item",
	"Trader Production Entry",
	"Trader Production Process",
)


def ensure_other_company() -> str:
	if not frappe.db.exists("Company", OTHER_COMPANY):
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": OTHER_COMPANY,
				"abbr": "TDR",
				"default_currency": "INR",
				"country": "India",
				"create_chart_of_accounts_based_on": "Standard Template",
				"chart_of_accounts": "Standard",
			}
		).insert()
	return OTHER_COMPANY


class RegisterTestCase(TraderDeskTestCase):
	def setUp(self):
		super().setUp()
		for doctype in REGISTER_DOCTYPES:
			frappe.db.delete(doctype)

	def item(self, name="Anjeer", opening=10, **values):
		return stock_register.save_item(
			COMPANY,
			{
				"item_name": name,
				"opening_qty": opening,
				"opening_date": DAY_1,
				"pack_weight": 5,
				"weight_unit": "Kg",
				**values,
			},
		)

	def row(self, item, date):
		return next(r for r in stock_register.register(COMPANY, date) if r.name == item)


class TestRegister(RegisterTestCase):
	def test_closing_carries_to_the_next_day(self):
		item = self.item()
		row = stock_register.save_row(COMPANY, DAY_1, item, {"issued": 2.5, "received": 1})
		self.assertEqual((row.opening, row.closing, row.total_weight), (10, 8.5, 42.5))
		stock_register.save_row(COMPANY, DAY_3, item, {"issued": 1})
		self.assertEqual((self.row(item, DAY_2).opening, self.row(item, DAY_2).closing), (8.5, 8.5))
		self.assertEqual((self.row(item, DAY_3).opening, self.row(item, DAY_3).closing), (8.5, 7.5))
		# Changing an old day moves every later balance.
		stock_register.save_row(COMPANY, DAY_1, item, {"issued": 0})
		self.assertEqual(self.row(item, DAY_3).closing, 10)

	def test_saving_one_cell_keeps_the_other(self):
		item = self.item()
		stock_register.save_row(COMPANY, DAY_1, item, {"issued": 3})
		row = stock_register.save_row(COMPANY, DAY_1, item, {"received": 4})
		self.assertEqual((row.issued, row.received, row.closing), (3, 4, 11))
		self.assertEqual(frappe.db.count("Trader Stock Movement", {"stock_item": item}), 1)

	def test_stock_can_go_below_zero_and_a_recount_fixes_it(self):
		item = self.item(opening=1)
		self.assertEqual(stock_register.save_row(COMPANY, DAY_1, item, {"issued": 2}).closing, -1)
		row = stock_register.save_row(COMPANY, DAY_1, item, {"counted": 4})
		self.assertEqual((row.issued, row.correction, row.closing), (2, 5, 4))
		# Counting again replaces the correction instead of adding to it.
		self.assertEqual(stock_register.save_row(COMPANY, DAY_1, item, {"counted": 3}).closing, 3)
		self.assertEqual(stock_register.save_row(COMPANY, DAY_1, item, {"counted": 0}).closing, 0)
		self.assertEqual(self.row(item, DAY_2).opening, 0)

	def test_refuses_impossible_entries(self):
		item = self.item()
		for date, values in (
			(DAY_1, {"issued": -1}),
			(DAY_1, {"counted": -1}),
			(add_days(DAY_1, -1), {"issued": 1}),
			(add_days(today(), 1), {"issued": 1}),
		):
			with self.subTest(date=date, values=values), self.assertRaises(frappe.ValidationError):
				stock_register.save_row(COMPANY, date, item, values)
		with self.assertRaises(frappe.ValidationError):
			self.item()  # same name twice
		stock_register.save_row(COMPANY, DAY_1, item, {"issued": 1})
		with self.assertRaises(frappe.ValidationError):
			stock_register.save_item(COMPANY, {"name": item, "opening_date": DAY_2})

	def test_companies_are_kept_apart(self):
		other = ensure_other_company()
		item = self.item()
		self.assertEqual(stock_register.register(other, DAY_1), [])
		for action in (
			lambda: stock_register.save_row(other, DAY_1, item, {"issued": 1}),
			lambda: stock_register.save_row(other, DAY_1, item, {"counted": 1}),
			lambda: stock_register.save_item(other, {"name": item, "item_name": "Taken"}),
		):
			with self.assertRaises(frappe.ValidationError):
				action()
		stock_register.save_row(COMPANY, DAY_1, item, {"issued": 1})
		with self.assertRaises(frappe.ValidationError):
			stock_register.save_row(other, DAY_1, item, {"issued": 5})
		self.assertEqual(self.row(item, DAY_1).issued, 1)

	def test_month_sheet_matches_the_daily_register(self):
		first = self.item()
		late = self.item("Late", opening=7, opening_date=DAY_2)
		stock_register.save_row(COMPANY, DAY_1, first, {"issued": 2})
		stock_register.save_row(COMPANY, DAY_2, first, {"received": 5, "counted": 12})
		stock_register.save_row(COMPANY, DAY_3, late, {"issued": 3})
		sheet = stock_register.register_range(COMPANY, DAY_1, DAY_3)
		self.assertEqual(sheet["dates"], [str(d) for d in (DAY_1, DAY_2, DAY_3)])
		for row in sheet["rows"]:
			for date, day in zip((DAY_1, DAY_2, DAY_3), row["days"], strict=True):
				daily = self.row(row["name"], date)
				self.assertEqual((day["opening"], day["closing"]), (daily.opening, daily.closing))
		for period in ((DAY_2, DAY_1), (DAY_1, add_days(DAY_1, 90))):
			with self.assertRaises(frappe.ValidationError):
				stock_register.register_range(COMPANY, *period)

	def test_demand_lists_what_ran_out(self):
		self.item("Full")
		gone, below = self.item("Gone", opening=2.4), self.item("Below", opening=3)
		self.item("Old", opening=0, disabled=1)
		stock_register.save_row(COMPANY, DAY_1, gone, {"issued": 2.4})
		stock_register.save_row(COMPANY, DAY_1, below, {"issued": 3.007})
		self.assertEqual([r.name for r in stock_register.demand(COMPANY, DAY_1)], [gone, below])
		self.assertEqual(self.row(below, DAY_1).closing, -0.007)

	def test_disabled_item_stays_visible_on_the_day_it_was_recounted(self):
		item = self.item(opening=6)
		stock_register.save_row(COMPANY, DAY_2, item, {"counted": 0})
		stock_register.save_item(COMPANY, {"name": item, "disabled": 1})
		self.assertEqual(self.row(item, DAY_2).correction, -6)
		self.assertEqual(stock_register.register(COMPANY, DAY_3), [])
		sheet = stock_register.register_range(COMPANY, DAY_2, DAY_3)
		self.assertEqual([r["name"] for r in sheet["rows"]], [item])
		self.assertEqual(stock_register.register_range(COMPANY, DAY_3, DAY_3)["rows"], [])

	def test_month_sheet_marks_days_before_the_first_count(self):
		self.item(opening_date=DAY_2)
		row = stock_register.register_range(COMPANY, DAY_1, DAY_3)["rows"][0]
		self.assertEqual([d["counted"] for d in row["days"]], [False, True, True])

	def test_daily_purchase_comes_from_received(self):
		item = self.item(supplier_name="Alpha & Co.")
		stock_register.save_row(COMPANY, DAY_1, item, {"issued": 1})
		self.assertEqual(stock_register.purchases(COMPANY, DAY_1, DAY_3), [])
		stock_register.save_row(COMPANY, DAY_2, item, {"received": 4})
		row = stock_register.purchases(COMPANY, DAY_1, DAY_3)[0]
		self.assertEqual((row.supplier, row.per_unit, row.gross), ("Alpha & Co.", 5, 20))
		stock_register.save_purchase(COMPANY, DAY_2, item, {"supplier": "Gamma", "per_unit": 6, "cost": 900})
		# Editing the quantity afterwards keeps the supplier and cost.
		stock_register.save_row(COMPANY, DAY_2, item, {"received": 5})
		row = stock_register.purchases(COMPANY, DAY_1, DAY_3)[0]
		self.assertEqual((row.supplier, row.gross, row.cost), ("Gamma", 30, 900))
		with self.assertRaises(frappe.ValidationError):
			stock_register.save_purchase(COMPANY, DAY_3, item, {"cost": 1})

	def test_a_cleared_purchase_cell_stays_empty(self):
		item = self.item(supplier_name="Alpha & Co.")
		stock_register.save_row(COMPANY, DAY_1, item, {"received": 4})
		saved = stock_register.save_purchase(COMPANY, DAY_1, item, {"supplier": ""})
		self.assertEqual((saved.supplier, saved.per_unit, saved.gross), ("", 5, 20))
		stock_register.save_purchase(COMPANY, DAY_1, item, {"per_unit": 0})
		row = stock_register.purchases(COMPANY, DAY_1, DAY_1)[0]
		self.assertEqual((row.supplier, row.per_unit, row.gross), ("", 0, None))
		# Another day still starts from the item.
		stock_register.save_row(COMPANY, DAY_2, item, {"received": 1})
		self.assertEqual(stock_register.purchases(COMPANY, DAY_2, DAY_2)[0].supplier, "Alpha & Co.")

	def test_pieces_are_not_multiplied_by_the_pack_size(self):
		item = self.item(pack_weight=6, weight_unit="Pieces")
		stock_register.save_row(COMPANY, DAY_1, item, {"received": 30})
		row = stock_register.purchases(COMPANY, DAY_1, DAY_1)[0]
		self.assertEqual((row.per_unit, row.gross), (0, 30))

	def test_a_save_that_met_another_save_starts_over(self):
		item = self.item()
		saved = frappe._dict(closing=1)
		clashes = [frappe.DuplicateEntryError, frappe.QueryDeadlockError, saved]
		with (
			patch.object(stock_register, "save_row", side_effect=clashes) as save,
			patch.object(frappe.db, "rollback") as rollback,
		):
			self.assertIs(register_api.save_row(item, '{"issued": 1}', str(DAY_1), COMPANY), saved)
		self.assertEqual((save.call_count, rollback.call_count), (3, 2))
		with (
			patch.object(stock_register, "save_row", side_effect=frappe.QueryDeadlockError) as save,
			patch.object(frappe.db, "rollback"),
			self.assertRaises(frappe.QueryDeadlockError),
		):
			register_api.save_row(item, '{"issued": 1}', str(DAY_1), COMPANY)
		self.assertEqual(save.call_count, register_api.SAVE_ATTEMPTS)

	def test_delete_transactions_keeps_the_register(self):
		from kordalo.setup.doctype.transaction_deletion_record.transaction_deletion_record import (
			get_doctypes_to_be_ignored,
		)

		self.assertLessEqual(set(REGISTER_DOCTYPES), set(get_doctypes_to_be_ignored()))

	def test_nothing_reaches_the_stock_ledger_or_accounts(self):
		before = [frappe.db.count(d) for d in ("Stock Ledger Entry", "GL Entry", "Item")]
		stock_register.save_row(COMPANY, DAY_1, self.item(), {"issued": 2, "received": 3})
		self.assertEqual([frappe.db.count(d) for d in ("Stock Ledger Entry", "GL Entry", "Item")], before)

	def test_only_trader_desk_people_can_use_it(self):
		item = self.item()
		email = "kc-td-register@example.com"
		if not frappe.db.exists("User", email):
			frappe.get_doc(
				{"doctype": "User", "email": email, "first_name": "Register", "send_welcome_email": 0}
			).insert(ignore_permissions=True)
		user = frappe.get_doc("User", email)
		self.addCleanup(frappe.set_user, "Administrator")

		user.append_roles("Sales User", "Stock User")
		user.save(ignore_permissions=True)
		frappe.set_user(email)
		for action in (
			lambda: register_api.register(COMPANY, str(DAY_1)),
			lambda: register_api.save_row(item, '{"issued": 1}', str(DAY_1), COMPANY),
			lambda: register_api.items(COMPANY),
		):
			with self.assertRaises(frappe.PermissionError):
				action()

		frappe.set_user("Administrator")
		user.reload()
		user.append_roles("Accounts User")
		user.save(ignore_permissions=True)
		frappe.set_user(email)
		register_api.save_row(item, '{"issued": 1}', str(DAY_1), COMPANY)
		self.assertEqual(register_api.register(COMPANY, str(DAY_1))[0].closing, 9)
		with self.assertRaises(frappe.PermissionError):
			register_api.run_import("", COMPANY)


class TestProduction(RegisterTestCase):
	def sheet(self, name):
		return next(p for p in production.production(COMPANY, DAY_1, DAY_3) if p.process_name == name)

	def save(self, process, **values):
		return production.save_entry(
			COMPANY, {"production_process": self.processes[process], "posting_date": DAY_1, **values}
		)

	def setUp(self):
		super().setUp()
		self.processes = production.ensure_processes(COMPANY)

	def test_loss_leaves_out_batches_not_weighed_yet(self):
		self.save("Parachinar Moongphali", input_qty=50, output_qty=45)
		self.save("Parachinar Moongphali", input_qty=33.3)
		totals = self.sheet("Parachinar Moongphali").totals
		self.assertEqual((totals["input_weight"], totals["loss"]), (50, 5))
		self.assertEqual((totals["loss_percent"], totals["pending_weight"]), (10, 33.3))

	def test_second_product_is_not_a_loss(self):
		self.save("Doda Pista", input_qty=30, output_qty=27.5, extra_qty=1.1)
		self.assertEqual(self.sheet("Doda Pista").totals["loss"], 1.4)

	def test_cartons_become_packs_and_show_in_the_packing_sheet(self):
		entry = self.save("Nakh Khubani", input_qty=2)
		self.save("Nakh Khubani", input_qty=1, output_qty=8)
		self.save("Doda Pista", input_qty=25, output_qty=24)
		self.assertEqual(self.sheet("Nakh Khubani").totals["loss"], 0.5)
		sheet = production.packing(COMPANY, DAY_1, DAY_3)
		self.assertEqual(sheet["rows"], [{"date": str(DAY_1), "packs": {self.processes["Nakh Khubani"]: 25}}])
		# A later change of carton size leaves recorded days alone.
		frappe.get_doc("Trader Production Process", self.processes["Nakh Khubani"]).update(
			{"unit_weight": 9}
		).save()
		production.save_entry(COMPANY, {"name": entry, "input_qty": 2, "output_qty": 0})
		self.assertEqual(frappe.db.get_value("Trader Production Entry", entry, "output_qty"), 17)

	def test_changing_the_cartons_updates_packs_nobody_typed(self):
		def packs(name):
			return frappe.db.get_value("Trader Production Entry", name, "output_qty")

		automatic = self.save("Kishta Khubani", input_qty=2)
		# The dialog sends the old number of packs back together with the new number of cartons.
		production.save_entry(COMPANY, {"name": automatic, "input_qty": 3, "output_qty": 20})
		self.assertEqual(packs(automatic), 30)
		typed = self.save("Kishta Khubani", input_qty=2, output_qty=19)
		production.save_entry(COMPANY, {"name": typed, "input_qty": 3, "output_qty": 19})
		self.assertEqual(packs(typed), 19)
		production.save_entry(COMPANY, {"name": automatic, "output_qty": 28})
		self.assertEqual(packs(automatic), 28)

	def test_guards(self):
		other = ensure_other_company()
		entry = self.save("Doda Pista", input_qty=25)
		for action in (
			lambda: self.save("Doda Pista", input_qty=0),
			lambda: self.save("Doda Pista", input_qty=5, output_qty=-1),
			lambda: production.delete_entry(other, entry),
			lambda: production.save_entry(other, {"name": entry, "input_qty": 1}),
			lambda: production.save_entry(
				other,
				{"production_process": self.processes["Doda Pista"], "posting_date": DAY_1, "input_qty": 1},
			),
		):
			with self.assertRaises(frappe.ValidationError):
				action()
		production.delete_entry(COMPANY, entry)
		self.assertEqual(self.sheet("Doda Pista").entries, [])

	def test_standard_processes_are_added_once(self):
		count = len(production.processes(COMPANY))
		production.ensure_processes(COMPANY)
		self.assertEqual(len(production.processes(COMPANY)), count)

	def test_a_process_in_other_letters_is_the_same_process(self):
		name = self.processes["Doda Pista"]
		frappe.db.set_value("Trader Production Process", name, "process_name", "doda pista")
		self.assertEqual(production.ensure_processes(COMPANY)["Doda Pista"], name)


def stock_count_workbook(extra_day: bool = False, change=None) -> str:
	"""A small workbook laid out like a trader's Stock Count file, with invented goods and numbers."""
	from openpyxl import Workbook

	wb = Workbook()
	ws = wb.active
	ws.title = "Stock Count"
	heads = ["11/01/26\n11/02/26", "11/02/26\n11/03/26", "11/03/26\n11/04/26", "11/04/26\n11/05/26"]
	ws.append([None, "STOCKS"])
	ws.append(
		[
			None,
			"ITEMS ",
			"Weight",
			heads[0],
			"QTY",
			None,
			heads[1],
			"QTY",
			None,
			heads[2],
			"Qty",
			None,
			heads[3],
			"Morning",
		]
	)
	ws.append(
		[
			None,
			None,
			"in kg",
			*(["Cl. St/\nOp. st", "Issued", "Received"] * 3),
			"Cl. ST",
			"Total\nWeight \nin gram",
		]
	)
	ws.append(
		[
			1,
			"Sample  Nuts",
			30,
			60,
			4,
			None,
			56,
			None,
			5,
			61,
			7 if extra_day else None,
			None,
			54 if extra_day else 61,
			"=D4*C4*1000",
		]
	)
	ws.append([2, "Sample Seeds ", 20, 2, 3, None, 37, None, None, 37, None, None, 37, "=D5*C5*1000"])
	ws.append([3, "Sample Gachak", 6, None, None, None, None, 2, 9, 7, None, None, 7, "=D6"])
	ws.append([4, "Sample Mix", None, 1, 3, None, -2, None, None, -2, None, None, -2, "=C7*1"])
	urdu = wb.create_sheet("Urdu Names")
	urdu.append(["Item (English)", "اردو نام"])
	urdu.append(["Sample Nuts", "نمونہ"])
	suppliers = wb.create_sheet("Suppliers")
	suppliers.append(["Item", "Supplier 1", "Supplier 2", "Supplier 3"])
	suppliers.append(["Sample Seeds", "Alpha & Co.", "Beta Foods"])
	roast = wb.create_sheet("Mongphali")
	roast.append([None])
	roast.append(["MongPhali"])
	roast.append(["Date:", "Kachi", None, "Cooked"])
	roast.append(["Nov,2026", "Weight"])
	roast.append([None, "Gujjar", "Para", "Gujjar", "Para"])
	roast.append([2, 80, 60, 70, 54])
	roast.append([2, None, 33.3, None, None])
	roast.append([31, 10, None, 9, None])
	packing = wb.create_sheet("All items")
	packing.append(["KAJU"])
	packing.append(["Date"])
	packing.append(["2026\nNov"])
	packing.append([3, 20, None, None, 18.6, *([None] * 5), 1, 10])
	if change:
		change(wb)
	buffer = io.BytesIO()
	wb.save(buffer)
	return base64.b64encode(buffer.getvalue()).decode()


class TestStockCountImport(RegisterTestCase):
	def test_import_matches_the_sheet_and_repeats_safely(self):
		content = stock_count_workbook()
		preview = stock_count_import.preview(COMPANY, content)
		self.assertEqual((preview["new_items"], preview["movements"], preview["production"]), (4, 5, 5))
		self.assertEqual(preview["corrections"], ["Sample Seeds (02-11-2026: +38)"])
		self.assertEqual(preview["negative"], ["Sample Mix (-2)"])
		self.assertEqual(preview["no_weight"], ["Sample Mix"])
		self.assertEqual(preview["pieces"], ["Sample Gachak"])
		self.assertEqual(preview["unfinished"], ["Parachinar Moongphali (02-11-2026: 33.3 kg)"])
		self.assertEqual(preview["problems"], ["Mongphali, row 8: the date cannot be read"])
		self.assertEqual(stock_register.items(COMPANY), [])

		stock_count_import.import_workbook(COMPANY, content)
		closing = {r.item_name: r.closing for r in stock_register.register(COMPANY, DAY_3)}
		self.assertEqual(
			closing, {"Sample Nuts": 61, "Sample Seeds": 37, "Sample Gachak": 7, "Sample Mix": -2}
		)
		first, second = stock_register.items(COMPANY)[:2]
		self.assertEqual((first.urdu_name, first.weight_unit), ("نمونہ", "Kg"))
		self.assertEqual((second.supplier_name, second.supplier_2), ("Alpha & Co.", "Beta Foods"))
		packs = production.packing(COMPANY, DAY_1, DAY_3)["rows"]
		self.assertEqual(sorted(packs[0]["packs"].values()), [10, 18.6])

		counts = [frappe.db.count(d) for d in ("Trader Stock Movement", "Trader Production Entry")]
		again = stock_count_import.import_workbook(COMPANY, content)
		self.assertEqual((again["new_items"], again["movements"], again["production"]), (0, 0, 0))
		self.assertEqual(again["skipped"], 10)
		self.assertEqual(
			[frappe.db.count(d) for d in ("Trader Stock Movement", "Trader Production Entry")], counts
		)

	def test_a_later_workbook_adds_only_the_new_days(self):
		stock_count_import.import_workbook(COMPANY, stock_count_workbook())
		item = stock_register.items(COMPANY)[0]
		stock_register.save_row(COMPANY, DAY_1, item.name, {"issued": 2})  # fixed by hand in Kordalo
		result = stock_count_import.import_workbook(COMPANY, stock_count_workbook(extra_day=True))
		self.assertEqual((result["new_items"], result["movements"]), (0, 1))
		self.assertEqual(self.row(item.name, DAY_1).issued, 2)
		self.assertEqual(self.row(item.name, DAY_3).closing, 56)

	def test_cells_below_zero_are_reported_and_do_not_stop_the_import(self):
		def change(wb):
			ws = wb["Stock Count"]
			ws["H4"], ws["J4"], ws["M4"] = -4, 65, 65  # issued "minus 4": the sheet's balance went up
			ws["C6"] = -6
			wb["Mongphali"]["D6"] = -70

		content = stock_count_workbook(change=change)
		self.assertEqual(
			stock_count_import.preview(COMPANY, content)["problems"],
			[
				"Sample Nuts (03-11-2026): less than zero was issued or received; "
				"the balance is kept as a recount",
				"Sample Gachak: the weight per pack is less than zero and is left out",
				"Mongphali, row 6: a weight is less than zero; the row is left out for Gujar Khan Moongphali",
				"Mongphali, row 8: the date cannot be read",
			],
		)
		stock_count_import.import_workbook(COMPANY, content)
		row = next(r for r in stock_register.register(COMPANY, DAY_2) if r.item_name == "Sample Nuts")
		self.assertEqual((row.issued, row.received, row.correction, row.closing), (0, 5, 4, 65))

	def test_a_process_in_other_letters_does_not_block_or_repeat_the_import(self):
		processes = production.ensure_processes(COMPANY)
		frappe.db.set_value(
			"Trader Production Process",
			processes["Gujar Khan Moongphali"],
			"process_name",
			"GUJAR KHAN moongphali",
		)
		content = stock_count_workbook()
		self.assertEqual(stock_count_import.import_workbook(COMPANY, content)["production"], 5)
		self.assertEqual(stock_count_import.preview(COMPANY, content)["production"], 0)

	def test_a_stray_cell_far_away_does_not_fill_the_memory(self):
		def far_down(wb):
			wb["Stock Count"].cell(1_000_000, 5).value = 1
			wb["Urdu Names"].cell(1_000_000, 16_000).value = 1

		self.assertEqual(
			stock_count_import.preview(COMPANY, stock_count_workbook(change=far_down))["items"], 4
		)
		grid = stock_count_import._grid
		with patch.object(stock_count_import, "MAX_ROWS", 5), self.assertRaises(frappe.ValidationError):
			stock_count_import.preview(COMPANY, stock_count_workbook())
		with patch.object(stock_count_import, "MAX_COLUMNS", 9), self.assertRaises(frappe.ValidationError):
			stock_count_import.preview(COMPANY, stock_count_workbook())
		with (
			patch.object(stock_count_import, "MAX_UNPACKED_BYTES", 1000),
			patch.object(stock_count_import, "_grid", side_effect=grid) as read,
			self.assertRaises(frappe.ValidationError),
		):
			stock_count_import.preview(COMPANY, stock_count_workbook())
		read.assert_not_called()

	def test_rejects_other_files(self):
		from openpyxl import Workbook

		buffer = io.BytesIO()
		Workbook().save(buffer)
		for content in (buffer.getvalue(), b"not a workbook"):
			with self.assertRaises(frappe.ValidationError):
				stock_count_import.preview(COMPANY, base64.b64encode(content).decode())

	def test_dates_are_read_from_the_heading(self):
		self.assertEqual(stock_count_import._opening_day("12/31/26\n01/01/27"), getdate("2027-01-01"))
		for heading in ("Weight", "12/31/26", "13/45/26 14/45/26", None):
			self.assertIsNone(stock_count_import._opening_day(heading))
