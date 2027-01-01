"""The Help assistant's read-only lookups in the asker's own data (kordalo_help.lookups)."""

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from kordalo_help import lookups

# Rows are dated in 2001 so no other test's data falls in the same days.
DAY = "2001-01-15"
CASHIER = "kh-lookups-cashier@example.com"
NOBODY = "kh-lookups-nobody@example.com"


def leaf(doctype: str) -> str:
	return frappe.db.get_value(doctype, {"is_group": 0}, "name", order_by="lft asc")


class TestLookups(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.company = frappe.db.get_value("Company", {}, "name", order_by="creation asc")
		cls.warehouse = frappe.db.get_value("Warehouse", {"is_group": 0}, "name", order_by="creation asc")

	def setUp(self):
		frappe.set_user("Administrator")
		self.made: list[tuple[str, str]] = []

	def tearDown(self):
		frappe.set_user("Administrator")
		for doctype, name in reversed(self.made):
			frappe.db.delete(doctype, {"name": name})
		for email in (CASHIER, NOBODY):
			if frappe.db.exists("User", email):
				frappe.delete_doc("User", email, force=True)

	# ------------------------------------------------------------ helpers

	def raw(self, doctype: str, **values) -> str:
		"""A row inserted as it is (no validation): the lookups only read these columns."""
		name = f"_KH-{frappe.generate_hash(length=10)}"
		frappe.get_doc({"doctype": doctype, "name": name, **values}).db_insert()
		self.made.append((doctype, name))
		return name

	def record(self, doctype: str, **values):
		doc = frappe.get_doc({"doctype": doctype, **values}).insert()
		self.made.append((doctype, doc.name))
		return doc

	def customer(self, name: str):
		return self.record(
			"Customer", customer_name=name, customer_group=leaf("Customer Group"), territory=leaf("Territory")
		)

	def gl(
		self,
		party_type: str,
		party: str,
		debit: float = 0,
		credit: float = 0,
		cancelled: int = 0,
		day: str = DAY,
	):
		self.raw(
			"GL Entry",
			company=self.company,
			party_type=party_type,
			party=party,
			debit=debit,
			credit=credit,
			is_cancelled=cancelled,
			posting_date=day,
		)

	def user(self, email: str, roles: list[str]) -> str:
		frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": "KH",
				"send_welcome_email": 0,
				"roles": [{"role": role} for role in roles],
			}
		).insert(ignore_permissions=True)
		return email

	def mine(self, result: dict) -> dict:
		return next(row for row in result["balances"] if row["company"] == self.company)

	# ------------------------------------------------------------ balances

	def test_customer_balance(self):
		customer = self.customer(f"_KH Ali {frappe.generate_hash(length=6)}")
		self.gl("Customer", customer.name, debit=700)
		self.gl("Customer", customer.name, credit=200)
		self.gl("Customer", customer.name, debit=999, cancelled=1)  # cancelled: not counted
		self.gl("Customer", customer.name, credit=500, day="2099-01-01")  # post-dated: not yet
		result = lookups.run("customer_balance", {"customer": customer.customer_name})
		self.assertEqual(result["customer"], customer.name)
		self.assertEqual(result["name"], customer.customer_name)
		row = self.mine(result)
		self.assertEqual((row["amount"], row["meaning"]), (500, "they owe the business"))

	def test_supplier_balance(self):
		supplier = self.record(
			"Supplier",
			supplier_name=f"_KH Mill {frappe.generate_hash(length=6)}",
			supplier_group=leaf("Supplier Group"),
		)
		self.gl("Supplier", supplier.name, credit=900)
		self.gl("Supplier", supplier.name, debit=400)
		row = self.mine(lookups.run("supplier_balance", {"supplier": supplier.supplier_name}))
		self.assertEqual((row["amount"], row["meaning"]), (500, "the business owes them"))

	def test_part_of_a_name_and_several_matches(self):
		token = frappe.generate_hash(length=8)
		one = self.customer(f"_KH {token} One")
		self.customer(f"_KH {token} Two")
		several = lookups.run("customer_balance", {"customer": token})
		self.assertEqual(len(several["matches"]), 2)
		self.assertEqual(several["note"], lookups.SEVERAL)
		self.assertEqual(lookups.run("customer_balance", {"customer": f"{token} One"})["customer"], one.name)
		self.assertIn("No customer", lookups.run("customer_balance", {"customer": "zz no such one"})["error"])

	# ------------------------------------------------------------ stock

	def test_stock_level(self):
		code = f"_KH Kaju {frappe.generate_hash(length=6)}"
		self.record(
			"Item",
			item_code=code,
			item_name=code,
			item_group=leaf("Item Group"),
			stock_uom="Nos",
			is_stock_item=1,
		)
		self.raw(
			"Bin", item_code=code, warehouse=self.warehouse, actual_qty=12, reserved_qty=2, projected_qty=10
		)
		result = lookups.run("stock_level", {"item": code})
		self.assertEqual((result["item"], result["unit"], result["total_in_stock"]), (code, "Nos", 12))
		[warehouse] = result["warehouses"]
		self.assertEqual(
			(
				warehouse["warehouse"],
				warehouse["in_stock"],
				warehouse["reserved"],
				warehouse["expected_after_orders"],
			),
			(self.warehouse, 12, 2, 10),
		)

	# ------------------------------------------------------------ sales

	def test_sales_summary(self):
		def sale(
			doctype="Sales Invoice", day=DAY, docstatus=1, net=0.0, total=0.0, unpaid=0.0, ret=0, **extra
		):
			self.raw(
				doctype,
				company=self.company,
				posting_date=day,
				docstatus=docstatus,
				base_net_total=net,
				base_grand_total=total,
				outstanding_amount=unpaid,
				is_return=ret,
				**extra,
			)

		sale(net=1000, total=1180, unpaid=180)
		sale(net=-100, total=-118, ret=1)
		sale(net=5000, total=5000, docstatus=0)  # a draft: not counted
		sale(net=7000, total=7000, day="2001-03-01")  # outside the dates
		sale("POS Invoice", net=50, total=59)  # till not closed yet: counted
		sale("POS Invoice", net=60, total=60, consolidated_invoice="SINV-X")  # in an invoice already
		# owed in another currency: the unpaid amount is turned into the company's
		sale(net=2800, total=2800, unpaid=10, party_account_currency="XYZ", conversion_rate=280)
		# a sale without an invoice (Trader Desk) counts; one billed later is in its invoice already
		self.raw("Delivery Note", company=self.company, posting_date=DAY, docstatus=1, per_billed=0,
			base_net_total=30, base_grand_total=30, is_return=0)  # fmt: skip
		self.raw("Delivery Note", company=self.company, posting_date=DAY, docstatus=1, per_billed=100,
			base_net_total=40, base_grand_total=40, is_return=0)  # fmt: skip
		result = lookups.run("sales_summary", {"from_date": "2001-01-31", "to_date": "2001-01-01"})
		self.assertEqual((result["from"], result["to"]), ("2001-01-01", "2001-01-31"))  # swapped
		row = next(r for r in result["companies"] if r["company"] == self.company)
		self.assertEqual(
			(row["sales"], row["returns"], row["sales_without_invoice"]),
			(4, 1, 1),
		)
		self.assertEqual(
			(row["net_sales"], row["total_with_tax"], row["still_unpaid_on_invoices"]),
			(3780, 3951, 2980),
		)

	def test_sales_summary_dates(self):
		frappe.local.message_log = []
		self.assertIn(
			"YYYY-MM-DD", lookups.run("sales_summary", {"from_date": "yesterday", "to_date": DAY})["error"]
		)
		for bad in ("2026-02-30", ""):
			self.assertIn(
				"real days", lookups.run("sales_summary", {"from_date": bad, "to_date": DAY})["error"]
			)
		self.assertEqual(frappe.local.message_log, [])  # no "Invalid Date" message for the person
		self.assertIn(
			"a year", lookups.run("sales_summary", {"from_date": "2000-01-01", "to_date": DAY})["error"]
		)

	# ------------------------------------------------------------ permissions

	def test_each_lookup_needs_the_role_its_screen_needs(self):
		customer = self.customer(f"_KH Shop {frappe.generate_hash(length=6)}")
		self.gl("Customer", customer.name, debit=100)
		frappe.set_user(self.user(CASHIER, ["Sales User"]))
		self.assertEqual(
			lookups.run("customer_balance", {"customer": customer.name}), {"error": lookups.NEEDS_ACCOUNTS}
		)
		self.assertEqual(
			lookups.run("sales_summary", {"from_date": DAY, "to_date": DAY}),
			{"error": lookups.NEEDS_ACCOUNTS},
		)
		# A cashier may see stock (as at the Point of Sale): the item just isn't there.
		self.assertIn("No item", lookups.run("stock_level", {"item": "zz no such item"})["error"])
		frappe.set_user("Administrator")
		frappe.set_user(self.user(NOBODY, []))
		self.assertEqual(lookups.run("stock_level", {"item": "anything"}), {"error": lookups.NEEDS_STOCK})

	# ------------------------------------------------------------ the whole business

	def here(self, result: dict) -> dict:
		return next(row for row in result["companies"] if row["company"] == self.company)

	def account(self, **values) -> str:
		name = f"_KH Account {frappe.generate_hash(length=8)}"
		return self.raw("Account", account_name=name, company=self.company, is_group=0, **values)

	def posted(self, account: str, debit: float = 0, credit: float = 0, day: str = DAY, **values):
		self.raw("GL Entry", company=self.company, account=account, debit=debit, credit=credit,
			posting_date=day, **values)  # fmt: skip

	def test_profit_summary(self):
		sales = self.account(root_type="Income")
		goods = self.account(root_type="Expense", account_type="Cost of Goods Sold")
		rent = self.account(root_type="Expense")
		asset = self.account(root_type="Asset")
		self.posted(sales, credit=1000)
		self.posted(sales, debit=100)  # a return
		self.posted(goods, debit=600)
		self.posted(rent, debit=50)
		self.posted(asset, debit=9999)  # not income or expense
		self.posted(rent, debit=77, is_cancelled=1)
		self.posted(rent, debit=77, day="2001-03-01")  # outside the dates
		self.posted(sales, debit=900, voucher_type="Period Closing Voucher")  # closing a year is no loss
		row = self.here(lookups.run("profit_summary", {"from_date": "2001-01-01", "to_date": "2001-01-31"}))
		self.assertEqual(
			(row["income"], row["cost_of_goods_sold"], row["other_expenses"], row["net_profit"]),
			(900, 600, 50, 250),
		)
		self.assertEqual([line["amount"] for line in row["biggest_expenses"]], [600, 50])

	def test_cash_and_bank(self):
		drawer = self.account(root_type="Asset", account_type="Cash")
		self.posted(drawer, debit=500)
		self.posted(drawer, credit=120)
		self.posted(drawer, debit=40, day="2099-01-01")  # not yet
		row = self.here(lookups.run("cash_and_bank", {}))
		title = frappe.db.get_value("Account", drawer, "account_name")
		[line] = [line for line in row["accounts"] if line["account"] == title]
		self.assertEqual((line["kind"], line["balance"]), ("Cash", 380))

	def test_who_owes(self):
		ali = self.customer(f"_KH Ali {frappe.generate_hash(length=6)}")
		paid = self.customer(f"_KH Paid {frappe.generate_hash(length=6)}")
		before = lookups.run("who_owes", {"side": "customers"})["companies"]
		before = next((r["total"] for r in before if r["company"] == self.company), 0) if isinstance(before, list) else 0  # fmt: skip
		self.gl("Customer", ali.name, debit=90_000_000)
		self.gl("Customer", paid.name, debit=100)
		self.gl("Customer", paid.name, credit=100)
		self.raw("Sales Invoice", company=self.company, customer=ali.name, docstatus=1, posting_date=DAY,
			due_date=DAY, outstanding_amount=70)  # fmt: skip
		row = self.here(lookups.run("who_owes", {"side": "customers"}))
		self.assertEqual(
			row["biggest"][0],
			{"name": ali.customer_name, "amount": 90_000_000, "overdue_on_invoices": 70},
		)
		self.assertEqual(row["total"] - before, 90_000_000)
		self.assertNotIn(paid.customer_name, [line["name"] for line in row["biggest"]])
		self.assertIn("error", lookups.run("who_owes", {"side": "everyone"}))

	def test_purchase_summary(self):
		def bought(doctype="Purchase Invoice", net=0.0, **extra):
			self.raw(doctype, company=self.company, posting_date=DAY, docstatus=1, base_net_total=net,
				base_grand_total=net, **extra)  # fmt: skip

		bought(net=800, outstanding_amount=300)
		bought(net=-50, is_return=1)
		bought("Purchase Receipt", net=70, per_billed=0)
		bought("Purchase Receipt", net=90, per_billed=100)  # in its invoice already
		row = self.here(lookups.run("purchase_summary", {"from_date": DAY, "to_date": DAY}))
		self.assertEqual((row["purchase_invoices"], row["returns"]), (1, 1))
		self.assertEqual(
			(row["net_purchases_on_invoices"], row["still_unpaid_on_invoices"]),
			(750, 300),
		)
		self.assertEqual(row["goods_received_without_an_invoice"], 70)

	def test_top_items(self):
		def sold(item: str, qty: float, amount: float, docstatus=1):
			invoice = self.raw("Sales Invoice", company=self.company, posting_date=DAY, docstatus=docstatus)
			self.raw("Sales Invoice Item", parent=invoice, parenttype="Sales Invoice", parentfield="items",
				item_code=item, item_name=item, stock_uom="Kg", stock_qty=qty, base_net_amount=amount)  # fmt: skip

		kaju, pista, badam = self.item(), self.item(), self.item()
		sold(kaju, 2, 500)
		sold(kaju, -1, -250)  # a return
		sold(pista, 1, 900)
		sold(badam, 9, 9000, docstatus=0)  # a draft
		row = self.here(lookups.run("top_items", {"from_date": DAY, "to_date": DAY}))
		self.assertEqual(
			[(line["item"], line["qty"], line["amount"]) for line in row["items"]],
			[(pista, 1, 900), (kaju, 1, 250)],
		)
		# Someone limited to one item doesn't see what the others sold.
		person = self.user(CASHIER, ["Accounts User"])
		self.record("User Permission", user=person, allow="Item", for_value=kaju)
		frappe.set_user(person)
		row = self.here(lookups.run("top_items", {"from_date": DAY, "to_date": DAY}))
		self.assertEqual([line["item"] for line in row["items"]], [kaju])

	def test_a_return_of_something_invoiced_is_not_taken_off_twice(self):
		def moved(doctype: str, net: float, **extra) -> str:
			return self.raw(doctype, company=self.company, posting_date=DAY, docstatus=1, base_net_total=net,
				base_grand_total=net, **extra)  # fmt: skip

		for doctype in ("Delivery Note", "Purchase Receipt"):
			billed = moved(doctype, 100, per_billed=100)
			moved(doctype, -40, per_billed=0, is_return=1, return_against=billed)  # its credit note has it
			unbilled = moved(doctype, 70, per_billed=0)
			moved(doctype, -20, per_billed=0, is_return=1, return_against=unbilled)
			moved(doctype, -5, per_billed=0, is_return=1)  # not tied to a delivery
		days = {"from_date": DAY, "to_date": DAY}
		self.assertEqual(self.here(lookups.run("sales_summary", days))["net_sales"], 45)
		bought = self.here(lookups.run("purchase_summary", days))
		self.assertEqual(bought["goods_received_without_an_invoice"], 45)

	def test_overdue_counts_each_instalment(self):
		customer = self.customer(f"_KH Qist {frappe.generate_hash(length=6)}")

		def bill(unpaid: float, parts: list[tuple[str, float]], rate: float = 1, **extra) -> str:
			name = self.raw("Sales Invoice", company=self.company, customer=customer.name, posting_date=DAY,
				docstatus=1, outstanding_amount=unpaid, due_date=parts[-1][0], conversion_rate=rate,
				**extra)  # fmt: skip
			for due, amount in parts:
				self.raw("Payment Schedule", parent=name, parenttype="Sales Invoice",
					parentfield="payment_schedule", due_date=due, payment_amount=amount,
					base_payment_amount=amount * rate)  # fmt: skip
			return name

		part_late = bill(80, [(DAY, 50), ("2099-01-01", 50)])  # 20 of the first 50 is paid
		bill(50, [(DAY, 50), ("2099-01-01", 50)])  # the first part is paid
		bill(30, [("2099-01-01", 30)])
		all_late = bill(10, [("2001-01-01", 5), (DAY, 5)])
		# billed in another currency, owed in the company's
		foreign = bill(200, [(DAY, 1), ("2099-01-01", 1)], rate=100, currency="USD", party_account_currency="INR")  # fmt: skip
		self.gl("Customer", customer.name, debit=90_000_000)
		found = lookups.run("list_documents", {"kind": "Sales Invoice", "show": "overdue", "party": customer.name})  # fmt: skip
		self.assertEqual(
			{document["number"]: document["overdue"] for document in found["documents"]},
			{part_late: 30, all_late: 10, foreign: 100},
		)
		self.assertEqual(found["documents"][0]["number"], all_late)  # the oldest first
		with patch.object(lookups, "_companies", return_value=[frappe._dict(name=self.company, default_currency="INR")]):  # fmt: skip
			row = self.here(lookups.run("who_owes", {"side": "customers"}))
		self.assertEqual(row["biggest"][0]["overdue_on_invoices"], 140)

	def item(self) -> str:
		code = f"_KH Item {frappe.generate_hash(length=8)}"
		self.record(
			"Item",
			item_code=code,
			item_name=code,
			item_group=leaf("Item Group"),
			stock_uom="Nos",
			is_stock_item=1,
		)
		return code

	def test_stock_alerts(self):
		low, gone, minus = self.item(), self.item(), self.item()
		self.raw("Item Reorder", parent=low, parenttype="Item", parentfield="reorder_levels",
			warehouse=self.warehouse, warehouse_reorder_level=10, warehouse_reorder_qty=50)  # fmt: skip
		for code, qty in ((low, 4), (gone, 0), (minus, -3)):
			self.raw("Bin", item_code=code, warehouse=self.warehouse, actual_qty=qty, projected_qty=qty)
		with patch.object(lookups, "MAX_ROWS", 10_000):  # whatever else is on the site
			result = lookups.run("stock_alerts", {})

		def found(kind: str) -> dict:
			return {line["item"]: line for line in result[kind]["first"]}

		self.assertEqual(found("to_reorder")[low]["reorder_qty"], 50)
		self.assertEqual(found("negative_stock")[minus]["in_stock"], -3)
		self.assertIn(gone, found("run_out"))
		self.assertNotIn(low, found("run_out"))

	def test_stock_alerts_follow_the_reorder_job(self):
		group = self.raw("Warehouse", warehouse_name="_KH All", company=self.company, is_group=1)
		shop, store, closed = (
			self.raw("Warehouse", warehouse_name=f"_KH {name}", company=self.company, parent_warehouse=group,
				disabled=disabled)
			for name, disabled in (("Shop", 0), ("Store", 0), ("Closed", 1))
		)  # fmt: skip

		def level(item: str, warehouse: str, at: float, qty: float = 5, **extra):
			self.raw("Item Reorder", parent=item, parenttype="Item", parentfield="reorder_levels",
				warehouse=warehouse, warehouse_reorder_level=at, warehouse_reorder_qty=qty, **extra)  # fmt: skip

		def stock(item: str, warehouse: str, qty: float):
			self.raw("Bin", item_code=item, warehouse=warehouse, actual_qty=qty, projected_qty=qty)

		never, plenty, short, off, old, template, variant = (self.item() for _ in range(7))
		level(never, shop, 10)  # never been there, so there is no Bin
		level(plenty, shop, 10, warehouse_group=group)  # 2 here, 20 in the group
		stock(plenty, shop, 2)
		stock(plenty, store, 18)
		level(short, shop, 10, warehouse_group=group)
		stock(short, shop, 2)
		stock(short, store, 3)
		level(off, closed, 10)
		level(old, shop, 10)
		frappe.db.set_value("Item", old, "end_of_life", "2001-01-01")
		level(template, shop, 7)
		frappe.db.set_value("Item", template, "has_variants", 1)
		frappe.db.set_value("Item", variant, "variant_of", template)

		def to_reorder() -> dict:
			with patch.object(lookups, "MAX_ROWS", 10_000):
				return {line["item"]: line for line in lookups.run("stock_alerts", {})["to_reorder"]["first"]}

		found = to_reorder()
		self.assertEqual(found[never]["expected_stock"], 0)
		self.assertEqual((found[short]["expected_stock"], found[short]["stock_counted_in_group"]), (5, group))
		self.assertEqual(found[variant]["reorder_level"], 7)
		for item in (plenty, off, old, template):
			self.assertNotIn(item, found)
		# Someone who sees only the shop can't be told about the group's total.
		person = self.user(CASHIER, ["Stock User"])
		self.record("User Permission", user=person, allow="Warehouse", for_value=shop)
		frappe.set_user(person)
		found = to_reorder()
		self.assertIn(never, found)
		self.assertNotIn(short, found)

	# ------------------------------------------------------------ documents and access

	def test_find_and_list_documents(self):
		customer = self.customer(f"_KH Shop {frappe.generate_hash(length=6)}")

		def bill(**values) -> str:
			return self.raw("Sales Invoice", company=self.company, customer=customer.name, posting_date=DAY,
				currency="INR", **values)  # fmt: skip

		unpaid = bill(docstatus=1, grand_total=500, outstanding_amount=200, due_date=DAY, status="Overdue")
		draft = bill(docstatus=0, grand_total=70, status="Draft")
		bill(docstatus=2, grand_total=10, status="Cancelled")
		found = lookups.run("find_document", {"number": unpaid})
		self.assertEqual(
			(found["kind"], found["state"], found["total"], found["unpaid"], found["party"]),
			("Sales Invoice", "submitted", 500, 200, customer.name),
		)
		self.assertEqual(found["this_person_may"], ["cancel"])

		def listed(show: str) -> list[str]:
			wanted = {"kind": "Sales Invoice", "show": show, "party": customer.customer_name}
			documents = lookups.run("list_documents", wanted)["documents"]
			return [document["number"] for document in documents]

		self.assertEqual(set(listed("latest")), {unpaid, draft})
		self.assertEqual(listed("drafts"), [draft])
		self.assertEqual(listed("unpaid"), [unpaid])
		self.assertEqual(listed("overdue"), [unpaid])
		self.assertIn("error", lookups.run("list_documents", {"kind": "User", "show": "latest", "party": ""}))
		self.assertIn(
			"no unpaid amount",
			lookups.run("list_documents", {"kind": "Sales Order", "show": "unpaid", "party": ""})["error"],
		)
		# Somebody who may not see it gets the same answer as for one that does not exist.
		frappe.set_user(self.user(NOBODY, []))
		hidden = lookups.run("find_document", {"number": unpaid})["error"]
		missing = lookups.run("find_document", {"number": "NO-SUCH-1"})["error"]
		self.assertEqual(hidden.replace(unpaid, ""), missing.replace("NO-SUCH-1", ""))
		self.assertIn("error", lookups.run("list_documents", {"kind": "Sales Invoice", "show": "latest", "party": ""}))  # fmt: skip

	def test_my_access(self):
		self.assertTrue(lookups.run("my_access", {})["is_administrator_of_this_kordalo"])
		frappe.set_user(self.user(CASHIER, ["Sales User"]))
		mine = lookups.run("my_access", {})
		self.assertFalse(mine["is_administrator_of_this_kordalo"])
		self.assertEqual(mine["roles"], ["Sales User"])
		self.assertIn("create", mine["can"]["Quotation"])
		self.assertIn("Purchase Invoice", mine["cannot_open"])
		# Everybody can open their own User (it is shared with them); that is no access to users.
		self.assertIn("User", mine["cannot_open"])
		frappe.set_user("Administrator")
		self.assertIn("create", lookups.run("my_access", {})["can"]["User"])
		# Only what they made themselves is not "can write".
		with patch.object(
			lookups, "get_role_permissions", return_value={"read": 1, "create": 1, "if_owner": {"write": 0}}
		):
			self.assertEqual(
				lookups.run("my_access", {})["can"]["Customer"],
				["read", "create", "write (only their own)"],
			)

	def test_the_unpaid_amount_has_its_own_currency(self):
		bill = self.raw("Sales Invoice", company=self.company, posting_date=DAY, docstatus=1, currency="USD",
			party_account_currency="INR", grand_total=10, outstanding_amount=2800)  # fmt: skip
		found = lookups.run("find_document", {"number": bill})
		self.assertEqual(
			(found["total"], found["currency"], found["unpaid"], found["unpaid_currency"]),
			(10, "USD", 2800, "INR"),
		)

	def test_a_role_that_sees_only_part_is_told_so(self):
		frappe.set_user(self.user(CASHIER, ["Auditor"]))
		days = {"from_date": DAY, "to_date": DAY}
		with patch("kordalo_help.lookups.frappe.log_error") as log_error:
			for name, arguments, missing in (
				("sales_summary", days, "Delivery Note"),
				("top_items", days, "Delivery Note"),
				("purchase_summary", days, "Purchase Receipt"),
				("who_owes", {"side": "customers"}, "Customer"),
				("who_owes", {"side": "suppliers"}, "Supplier"),
				("customer_balance", {"customer": "x"}, "Customer"),
			):
				error = lookups.run(name, arguments)["error"]
				self.assertIn(missing, error, name)
				self.assertIn("Accounts User", error, name)
		log_error.assert_not_called()
		# What they may see has its currency, though they can't open a Company.
		companies = lookups._companies()
		self.assertTrue(companies)
		self.assertTrue(all(company.default_currency for company in companies))

	def test_money_lookups_need_an_accounts_role(self):
		frappe.local.message_log = []
		frappe.set_user(self.user(CASHIER, ["Sales User", "Stock User"]))
		days = {"from_date": DAY, "to_date": DAY}
		for name, arguments in (
			("who_owes", {"side": "customers"}),
			("purchase_summary", days),
			("profit_summary", days),
			("cash_and_bank", {}),
			("top_items", days),
		):
			self.assertEqual(lookups.run(name, arguments), {"error": lookups.NEEDS_ACCOUNTS}, name)
		self.assertEqual(frappe.local.message_log, [])  # nothing pops up on the person's screen
		frappe.set_user("Administrator")
		frappe.set_user(self.user(NOBODY, []))
		self.assertEqual(lookups.run("stock_alerts", {}), {"error": lookups.NEEDS_STOCK})

	def test_someone_limited_to_one_company_sees_only_that_company(self):
		other = self.raw("Company", company_name="_KH Other Co", abbr="KHO", default_currency="INR")
		for company in (self.company, other):
			self.raw("Sales Invoice", company=company, posting_date=DAY, docstatus=1, base_net_total=10,
				base_grand_total=10)  # fmt: skip
			income = self.raw("Account", account_name="_KH Sales", company=company, root_type="Income")
			self.raw("GL Entry", company=company, account=income, credit=10, posting_date=DAY)
		days = {"from_date": DAY, "to_date": DAY}

		def companies(name: str) -> set[str]:
			return {row["company"] for row in lookups.run(name, days)["companies"]}

		self.assertEqual(companies("profit_summary"), {self.company, other})
		person = self.user(CASHIER, ["Accounts User"])
		self.record("User Permission", user=person, allow="Company", for_value=self.company)
		frappe.set_user(person)
		for name in ("sales_summary", "profit_summary"):
			self.assertEqual(companies(name), {self.company}, name)
		self.assertEqual(lookups.run("my_access", {})["companies"], [self.company])

	# ------------------------------------------------------------ Trader Desk's Stock Register

	def test_the_register_is_offered_only_where_there_is_one(self):
		with patch.object(lookups, "has_register", return_value=False):
			self.assertNotIn("register_stock", [tool["name"] for tool in lookups.tools()])
			self.assertEqual(
				lookups.run("register_stock", {"item": "", "date": DAY}), {"error": lookups.NEEDS_REGISTER}
			)
		with patch.object(lookups, "has_register", return_value=True):
			self.assertIn("register_stock", [tool["name"] for tool in lookups.tools()])

	def test_register_stock(self):
		if not lookups.has_register():
			self.skipTest("this site has no Trader Desk")
		name = f"_KH Register {frappe.generate_hash(length=6)}"
		item = self.raw("Trader Stock Item", item_name=name, company=self.company, opening_date="2001-01-01",
			opening_qty=10)  # fmt: skip
		self.raw("Trader Stock Movement", stock_item=item, company=self.company, posting_date=DAY, issued=4)
		[line] = self.here(lookups.run("register_stock", {"item": name.lower(), "date": DAY}))["items"]
		self.assertEqual((line["opening"], line["issued"], line["closing"]), (10, 4, 6))
		frappe.set_user(self.user(NOBODY, []))
		self.assertEqual(
			lookups.run("register_stock", {"item": name, "date": DAY}), {"error": lookups.NEEDS_REGISTER}
		)

	def test_every_lookup_matches_its_description(self):
		self.assertEqual({tool["name"] for tool in lookups.TOOLS}, set(lookups.HANDLERS))
		for tool in lookups.TOOLS:
			self.assertEqual(tool["input_schema"]["required"], list(lookups.HANDLERS[tool["name"]][1]))

	# ------------------------------------------------------------ never raises

	def test_run_never_raises(self):
		self.assertIn("error", lookups.run("delete_everything", {}))
		self.assertIn("Say which", lookups.run("customer_balance", "not a dict")["error"])
		with (
			patch.object(lookups, "_party_balance", side_effect=RuntimeError("boom")),
			patch("kordalo_help.lookups.frappe.log_error") as log_error,
		):
			self.assertIn("failed", lookups.run("customer_balance", {"customer": "x"})["error"])
		log_error.assert_called_once()

		def refuses(*_):
			frappe.throw("No permission for Bin", frappe.PermissionError)

		frappe.local.message_log = []
		with patch.object(lookups, "_party_balance", side_effect=refuses):
			self.assertEqual(
				lookups.run("customer_balance", {"customer": "x"}), {"error": lookups.NEEDS_ROLE}
			)
		self.assertEqual(frappe.local.message_log, [])  # the refusal doesn't pop up on their screen
		self.assertEqual(
			lookups.summary("customer_balance", {"customer": "  Ali   Traders "}),
			"customer balance: Ali Traders",
		)
