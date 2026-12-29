import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, formatdate, getdate, today


class TraderStockMovement(Document):
	def autoname(self):
		# One row per item per day; the name enforces it even when two people save at once.
		self.name = f"{self.stock_item}-{getdate(self.posting_date)}"

	def validate(self):
		item = frappe.db.get_value(
			"Trader Stock Item", self.stock_item, ["company", "item_name", "opening_date"], as_dict=True
		)
		if not item or item.company != self.company:
			frappe.throw(_("This item is not in {0}'s stock register.").format(self.company))
		if flt(self.issued) < 0 or flt(self.received) < 0:
			frappe.throw(_("Issued and received cannot be negative."))
		if getdate(self.posting_date) < getdate(item.opening_date):
			frappe.throw(
				_("{0} is only counted from {1}.").format(item.item_name, formatdate(item.opening_date))
			)
		if getdate(self.posting_date) > getdate(today()):
			frappe.throw(_("Stock cannot be recorded for a future day."))
