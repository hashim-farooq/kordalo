import frappe
from frappe import _
from frappe.model.document import Document


class TraderStockItem(Document):
	def validate(self):
		self.item_name = " ".join((self.item_name or "").split())
		if frappe.db.exists(
			"Trader Stock Item",
			{"company": self.company, "item_name": self.item_name, "name": ["!=", self.name or ""]},
		):
			frappe.throw(_("{0} is already in the stock register.").format(self.item_name))
		if not self.is_new():
			if self.has_value_changed("company"):
				frappe.throw(_("A register item cannot move to another company."))
			first = frappe.db.get_value(
				"Trader Stock Movement",
				{"stock_item": self.name},
				"posting_date",
				order_by="posting_date asc",
			)
			if first and frappe.utils.getdate(self.opening_date) > first:
				frappe.throw(
					_("{0} has entries from {1}; its opening date cannot be later.").format(
						self.item_name, frappe.utils.formatdate(first)
					)
				)
