"""Roasting, frying, shelling and packing: what went in, what came out and what was lost.

Weights only, like the stock register; nothing is posted to the stock ledger or the accounts.
"""

import frappe
from frappe import _
from frappe.utils import flt, getdate

from trader_desk.stock_register import qty

ROAST = {"input_label": "Kachi", "output_label": "Cooked", "loss_label": "Sungri"}
FRY = {"input_label": "Non-fry", "output_label": "Fry", "loss_label": "Chura"}
PACK = {"kind": "Packing", "input_label": "Cartons issued", "output_label": "1 kg packs"}

# The trader's production sheets, in their order.
DEFAULT_PROCESSES = (
	{"process_name": "Gujar Khan Moongphali", "section": "Mongphali", **ROAST},
	{"process_name": "Parachinar Moongphali", "section": "Mongphali", **ROAST},
	{
		"process_name": "Doda Pista",
		"section": "Pista",
		"input_label": "Uncooked",
		"output_label": "Cooked",
		"extra_label": "Maghaz",
		"loss_label": "Soogh / Chilka",
	},
	{
		"process_name": "Abdul Wadi Badam Giri",
		"section": "Badam Giri",
		"input_label": "With shell",
		"output_label": "Giri",
		"loss_label": "Shell",
	},
	{
		"process_name": "Chilgoza Giri",
		"section": "Chilgoza",
		"input_label": "With shell",
		"output_label": "Giri",
		"loss_label": "Shell",
	},
	{"process_name": "Kaju Fry 180", "section": "Kaju", "in_packing_sheet": 1, **FRY},
	{"process_name": "Kaju Fry 240", "section": "Kaju", "in_packing_sheet": 1, **FRY},
	{"process_name": "Kaju Fry 320", "section": "Kaju", "in_packing_sheet": 1, **FRY},
	{"process_name": "Kishta Khubani", "unit_weight": 10, **PACK},
	{"process_name": "Mewa Lamba / Sunderkhani", "unit_weight": 10, **PACK},
	{"process_name": "Nakh Khubani", "unit_weight": 8.5, **PACK},
	{
		"process_name": "Peanut Rewari",
		"section": "Packing",
		"in_packing_sheet": 1,
		"input_label": "5 kg packing",
		"output_label": "1 kg packing",
		"loss_label": "Chura",
	},
	{"process_name": "Maghaz Channa", "unit_weight": 1, **PACK},
	{"process_name": "Desi Gol Khubani", "unit_weight": 10, **PACK},
	{"process_name": "Chuwara Tora", "unit_weight": 45, **PACK},
	{"process_name": "Chuwara Box", "unit_weight": 10, **PACK},
	{"process_name": "Desi Gol Mewa", "unit_weight": 10, **PACK},
	{"process_name": "Desi Lamba Mewa", "unit_weight": 10, **PACK},
)


def standard_processes(company: str) -> dict[str, str]:
	"""The standard processes this company already has: record name by process.

	Looked up one by one in the database, so "doda pista" counts as "Doda Pista", exactly as it does
	when the record refuses a second one with the same name.
	"""
	found = {
		p["process_name"]: frappe.db.get_value(
			"Trader Production Process", {"company": company, "process_name": p["process_name"]}
		)
		for p in DEFAULT_PROCESSES
	}
	return {process: name for process, name in found.items() if name}


def ensure_processes(company: str) -> dict[str, str]:
	"""Create the standard processes this company does not have yet; return name by process."""
	existing = standard_processes(company)
	for order, values in enumerate(DEFAULT_PROCESSES, start=1):
		if values["process_name"] in existing:
			continue
		doc = frappe.new_doc("Trader Production Process")
		doc.update({"kind": "Weight", "unit_weight": 1, "sort_order": order, "company": company})
		if values.get("kind") == "Packing":
			doc.update({"section": "Packing", "in_packing_sheet": 1})
		doc.update(values)
		doc.insert()
		existing[doc.process_name] = doc.name
	return existing


def processes(company: str) -> list[dict]:
	return frappe.get_all(
		"Trader Production Process",
		filters={"company": company, "disabled": 0},
		fields=[
			"name",
			"process_name",
			"section",
			"kind",
			"input_label",
			"output_label",
			"extra_label",
			"loss_label",
			"unit_weight",
			"in_packing_sheet",
		],
		order_by="sort_order asc, process_name asc",
		limit=0,
	)


def _entries(company: str, from_date, to_date) -> list[dict]:
	entries = frappe.get_all(
		"Trader Production Entry",
		filters={"company": company, "posting_date": ["between", [getdate(from_date), getdate(to_date)]]},
		fields=[
			"name",
			"production_process",
			"posting_date",
			"input_qty",
			"unit_weight",
			"output_qty",
			"extra_qty",
		],
		order_by="posting_date asc, creation asc",
		limit=0,
	)
	for e in entries:
		e.input_weight = qty(flt(e.input_qty) * (flt(e.unit_weight) or 1))
		# No finished weight yet: still being made, so it is not counted as a loss.
		e.pending = not flt(e.output_qty) and not flt(e.extra_qty)
		e.loss = 0.0 if e.pending else qty(e.input_weight - flt(e.output_qty) - flt(e.extra_qty))
	return entries


def production(company: str, from_date, to_date) -> list[dict]:
	"""Each process with its batches and totals for the period."""
	by_process: dict[str, list] = {}
	for entry in _entries(company, from_date, to_date):
		by_process.setdefault(entry.production_process, []).append(entry)
	result = processes(company)
	for process in result:
		process.entries = by_process.get(process.name, [])
		finished = [e for e in process.entries if not e.pending]
		used = sum(e.input_weight for e in finished)
		process.totals = {
			"input_weight": qty(used),
			"output_qty": qty(sum(flt(e.output_qty) for e in finished)),
			"extra_qty": qty(sum(flt(e.extra_qty) for e in finished)),
			"loss": qty(sum(e.loss for e in finished)),
			"pending_weight": qty(sum(e.input_weight for e in process.entries if e.pending)),
		}
		process.totals["loss_percent"] = flt(process.totals["loss"] / used * 100, 2) if used else 0
	return result


def packing(company: str, from_date, to_date) -> dict:
	"""The Packing Dept. sheet: finished 1 kg packs per day and product."""
	columns = [p for p in processes(company) if p.in_packing_sheet]
	names = {p.name for p in columns}
	days: dict = {}
	for entry in _entries(company, from_date, to_date):
		if entry.production_process in names:
			day = days.setdefault(str(entry.posting_date), {})
			day[entry.production_process] = qty(day.get(entry.production_process, 0) + flt(entry.output_qty))
	return {
		"columns": [{"name": p.name, "label": p.process_name} for p in columns],
		"rows": [{"date": date, "packs": packs} for date, packs in sorted(days.items())],
	}


def _own_entry(company: str, name: str):
	doc = frappe.get_doc("Trader Production Entry", name)
	if doc.company != company:
		frappe.throw(_("This entry does not belong to {0}.").format(company))
	return doc


def save_entry(company: str, values: dict) -> str:
	if values.get("name"):
		doc = _own_entry(company, values["name"])
	else:
		doc = frappe.new_doc("Trader Production Entry")
		doc.update({"company": company, "production_process": values.get("production_process")})
	for field in ("posting_date", "input_qty", "output_qty", "extra_qty"):
		if field in values:
			doc.set(field, values[field])
	doc.save()
	return doc.name


def delete_entry(company: str, name: str) -> None:
	_own_entry(company, name).delete()
