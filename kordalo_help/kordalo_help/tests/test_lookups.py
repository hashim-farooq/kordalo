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
		self.assertEqual(
			lookups.summary("customer_balance", {"customer": "  Ali   Traders "}),
			"customer balance: Ali Traders",
		)
