import frappe
from frappe import _
from frappe.model.document import Document


class TraderDeskCompanySettings(Document):
	def validate(self):
		for field in ("default_cash_account", "default_warehouse"):
			value = self.get(field)
			if value:
				doctype = "Account" if field == "default_cash_account" else "Warehouse"
				if frappe.db.get_value(doctype, value, "company") != self.company:
					frappe.throw(_("{0} does not belong to {1}.").format(value, self.company))
