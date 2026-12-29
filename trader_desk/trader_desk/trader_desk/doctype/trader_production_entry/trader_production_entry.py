import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate, today


def _packs(entry) -> float:
	return flt(flt(entry.input_qty) * (flt(entry.unit_weight) or 1), 6)


class TraderProductionEntry(Document):
	def validate(self):
		process = frappe.db.get_value(
			"Trader Production Process",
			self.production_process,
			["company", "kind", "unit_weight"],
			as_dict=True,
		)
		if not process or process.company != self.company:
			frappe.throw(_("This process does not belong to {0}.").format(self.company))
		if min(flt(self.input_qty), flt(self.output_qty), flt(self.extra_qty)) < 0:
			frappe.throw(_("Weights cannot be negative."))
		if flt(self.input_qty) <= 0:
			frappe.throw(_("Enter how much went in."))
		if getdate(self.posting_date) > getdate(today()):
			frappe.throw(_("Production cannot be recorded for a future day."))
		if self.is_new():
			# Kept on the entry, so changing a process later does not rewrite old days.
			self.unit_weight = flt(process.unit_weight) or 1
		if process.kind == "Packing" and (not flt(self.output_qty) or self._packs_still_automatic()):
			self.output_qty = _packs(self)

	def _packs_still_automatic(self) -> bool:
		"""The packs were worked out from the cartons and nobody typed another number since."""
		before = self.get_doc_before_save()
		return bool(before) and flt(self.output_qty, 6) == flt(before.output_qty, 6) == _packs(before)
