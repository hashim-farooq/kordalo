import frappe
from frappe import _
from frappe.model.document import Document


class TraderProductionProcess(Document):
	def validate(self):
		self.process_name = " ".join((self.process_name or "").split())
		if frappe.db.exists(
			"Trader Production Process",
			{"company": self.company, "process_name": self.process_name, "name": ["!=", self.name or ""]},
		):
			frappe.throw(_("{0} already exists.").format(self.process_name))
