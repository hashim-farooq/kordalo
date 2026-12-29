"""Bring the "Stock Count" workbook into the stock register: items, every day's issued and received,
Urdu names, suppliers and the production sheets. ``preview`` reports what would happen and writes nothing.

Importing again only adds what is missing: an item, a day of an item, or a day of a process that
Kordalo already has is never changed.
"""

import base64
import datetime
import io
import math
import re
import zipfile

import frappe
from frappe import _
from frappe.utils import flt, getdate, today

from trader_desk import production
from trader_desk.stock_register import qty

DATE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{2,4})")
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
# Goods whose "weight" is a number of pieces when the sheet's own weight formula does not say kg.
PIECE_GOODS = ("gachak", "tokri", "claric")
# Far above any real workbook (three columns a day), so a damaged file cannot use up the server's memory.
MAX_ROWS = 3000
MAX_COLUMNS = 4000
MAX_UNPACKED_BYTES = 60 * 1024 * 1024

# sheet -> (process, input column, output column, extra column), columns counted from 1
PRODUCTION_SHEETS = {
	"Mongphali": (("Gujar Khan Moongphali", 2, 4, None), ("Parachinar Moongphali", 3, 5, None)),
	"Pista": (("Doda Pista", 2, 3, 5),),
	"Abdul Wadi Badam Giri": (("Abdul Wadi Badam Giri", 2, 3, None),),
	"Chilgoza": (("Chilgoza Giri", 2, 3, None),),
	"All items": (
		("Kaju Fry 180", 2, 5, None),
		("Kaju Fry 240", 3, 6, None),
		("Kaju Fry 320", 4, 7, None),
		("Kishta Khubani", 11, 12, None),
		("Peanut Rewari", 13, 14, None),
		("Nakh Khubani", 16, 17, None),
		("Mewa Lamba / Sunderkhani", 18, 19, None),
		("Maghaz Channa", 20, 20, None),
		("Desi Gol Khubani", 21, 22, None),
		("Chuwara Tora", 23, 24, None),
		("Chuwara Box", 25, 26, None),
		("Desi Gol Mewa", 27, 28, None),
		("Desi Lamba Mewa", 29, 30, None),
	),
}


def clean(value) -> str:
	return " ".join(str(value if value is not None else "").split())[:140]


def number(value) -> float | None:
	"""A cell's number, or None when it is empty or text."""
	if isinstance(value, bool) or value is None:
		return None
	try:
		found = float(value if isinstance(value, int | float) else str(value).replace(",", "").strip())
	except (ValueError, OverflowError):
		return None
	return found if math.isfinite(found) else None


def _load(content):
	from openpyxl import load_workbook

	try:
		if isinstance(content, str):
			content = base64.b64decode(content.split(",", 1)[-1])
		with zipfile.ZipFile(io.BytesIO(content)) as archive:
			size = sum(part.file_size for part in archive.infolist())
	except (ValueError, zipfile.BadZipFile):
		frappe.throw(_("This is not an Excel workbook (.xlsx) that can be read."))
	if size > MAX_UNPACKED_BYTES:
		frappe.throw(_("This workbook is too large to import."))
	try:
		# read_only reads the sheets row by row instead of building every cell up to the last one used.
		values = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
		formulas = load_workbook(io.BytesIO(content), read_only=True, data_only=False)
	except Exception:
		frappe.throw(_("This is not an Excel workbook (.xlsx) that can be read."))
	if "Stock Count" not in values.sheetnames:
		frappe.throw(_('This workbook has no "Stock Count" sheet.'))
	return values, formulas


def _grid(ws) -> list[tuple]:
	"""The sheet's rows, each up to its last filled cell."""
	ws.reset_dimensions()  # the size written in the file is only a hint and can be wrong
	rows = []
	for row_no, row in enumerate(ws.iter_rows(max_row=MAX_ROWS + 1, values_only=True), start=1):
		width = len(row)
		while width and row[width - 1] in (None, ""):
			width -= 1
		if width > MAX_COLUMNS or (width and row_no > MAX_ROWS):
			frappe.throw(
				_("The {0} sheet is too large to import: at most {1} rows and {2} columns.").format(
					ws.title, MAX_ROWS, MAX_COLUMNS
				)
			)
		rows.append(row[:width])
	return rows


def _cell(row, column: int):
	return row[column - 1] if column <= len(row) else None


def _opening_day(value):
	"""A balance column is headed "closing date / opening date"; its movements are on the second."""
	found = DATE.findall(str(value or ""))
	if len(found) != 2:
		return None
	month, day, year = (int(part) for part in found[1])
	try:
		return datetime.date(year + 2000 if year < 100 else year, month, day)
	except ValueError:
		return None


def _day_columns(rows: list[tuple]) -> tuple[int, list[tuple]]:
	"""(index of the header row, [(balance column, day)]) of the Stock Count sheet."""
	for index, row in enumerate(rows[:10]):
		if clean(_cell(row, 2)).lower() != "items" or index + 1 >= len(rows):
			continue
		labels = rows[index + 1]
		columns = []
		for column in range(1, len(row) + 1):
			day = _opening_day(_cell(row, column))
			if (
				day
				and clean(_cell(labels, column + 1)).lower() == "issued"
				and clean(_cell(labels, column + 2)).lower() == "received"
			):
				columns.append((column, day))
		if columns:
			days = [day for _column, day in columns]
			if days != sorted(set(days)):
				frappe.throw(_("The dates across the Stock Count sheet are not in order."))
			return index, columns
	frappe.throw(_("The Stock Count sheet does not have the expected item and date headings."))


def _weight_unit(name: str, weight: float, formula) -> str:
	formula = str(formula or "").replace(" ", "")
	if "*1000" in formula:
		return "Kg"
	if re.fullmatch(r"=[A-Z]+\d+(\*[A-Z]+\d+)?", formula):
		return "Pieces"  # quantity x pieces per box, or just the quantity
	if weight == 1 or any(word in name.lower() for word in PIECE_GOODS):
		return "Pieces"
	return "Kg"


def _pairs(workbook, sheet: str) -> dict[str, tuple]:
	if sheet not in workbook.sheetnames:
		return {}
	return {clean(row[0]).lower(): row[1:] for row in _grid(workbook[sheet])[1:] if row and clean(row[0])}


def _read_items(values, formulas) -> tuple[list[dict], list[str]]:
	rows, formula_rows = _grid(values["Stock Count"]), _grid(formulas["Stock Count"])
	header, columns = _day_columns(rows)
	weight_column = columns[-1][0] + 3
	# The last balance column has no movements after it; the total weight follows it.
	for column in range(columns[-1][0] + 3, max(len(rows[header]), len(rows[header + 1])) + 1):
		if clean(_cell(rows[header + 1], column)).lower().startswith("total"):
			weight_column = column
			break
	urdu, suppliers = _pairs(values, "Urdu Names"), _pairs(values, "Suppliers")
	items, problems, seen = [], [], set()
	for index in range(header + 2, len(rows)):
		row = rows[index]
		name = clean(_cell(row, 2))
		if not name:
			continue
		if name.lower() in seen:
			frappe.throw(_("{0} is in the Stock Count sheet twice.").format(name))
		seen.add(name.lower())
		opening = qty(number(_cell(row, columns[0][0])))
		balance, movements = opening, []
		for column, day in columns:
			sheet_issued = qty(number(_cell(row, column + 1)))
			sheet_received = qty(number(_cell(row, column + 2)))
			shown = number(_cell(row, column + 3))
			if shown is None:
				shown = balance - sheet_issued + sheet_received
			# The register takes no negative entries; the balance they led to is kept as a recount.
			issued, received = max(sheet_issued, 0.0), max(sheet_received, 0.0)
			if (issued, received) != (sheet_issued, sheet_received):
				problems.append(
					_(
						"{0} ({1}): less than zero was issued or received; the balance is kept as a recount"
					).format(name, f"{day:%d-%m-%Y}")
				)
			expected = qty(balance - issued + received)
			# Where the sheet's next balance is not opening - issued + received, someone recounted or
			# changed the unit; keep the sheet's figure and record the difference.
			correction = qty(shown - expected)
			balance = qty(expected + correction)
			if issued or received or correction:
				movements.append(
					{"date": day, "issued": issued, "received": received, "correction": correction}
				)
		weight = qty(number(_cell(row, 3)))
		if weight < 0:
			problems.append(_("{0}: the weight per pack is less than zero and is left out").format(name))
			weight = 0.0
		supplier = [clean(s) for s in (suppliers.get(name.lower()) or ())[:3]]
		supplier += [""] * (3 - len(supplier))
		items.append(
			{
				"item_name": name,
				"urdu_name": clean((urdu.get(name.lower()) or ("",))[0]),
				"pack_weight": weight,
				"weight_unit": _weight_unit(name, weight, _cell(formula_rows[index], weight_column)),
				"supplier_name": supplier[0],
				"supplier_2": supplier[1],
				"supplier_3": supplier[2],
				"opening_qty": opening,
				"opening_date": columns[0][1],
				"sort_order": len(items) + 1,
				"movements": movements,
				"closing": balance,
			}
		)
	return items, problems


def _sheet_month(rows: list[tuple]) -> tuple[int, int] | None:
	"""(year, month) from a heading such as "Dec,2026" in the first column."""
	for row in rows[:5]:
		text = clean(_cell(row, 1)).lower()
		year = re.search(r"\b(20\d\d)\b", text)
		month = next((n for n, name in enumerate(MONTHS, start=1) if name in text), None)
		if year and month:
			return int(year.group(1)), month
	return None


def _read_production(values) -> tuple[list[dict], list[str]]:
	entries, problems = [], []
	for sheet, lines in PRODUCTION_SHEETS.items():
		if sheet not in values.sheetnames:
			continue
		rows = _grid(values[sheet])
		month = _sheet_month(rows)
		for row_no, row in enumerate(rows, start=1):
			day = number(_cell(row, 1))
			if day is None:
				continue
			found = []
			for process, input_column, output_column, extra_column in lines:
				used = qty(number(_cell(row, input_column)))
				made = qty(number(_cell(row, output_column)))
				extra = qty(number(_cell(row, extra_column))) if extra_column else 0.0
				if min(used, made, extra) < 0:
					problems.append(
						_("{0}, row {1}: a weight is less than zero; the row is left out for {2}").format(
							sheet, row_no, process
						)
					)
				elif used > 0:
					found.append({"process": process, "input": used, "output": made, "extra": extra})
				elif made or extra:
					problems.append(
						_("{0}, row {1}: finished weight without a raw weight").format(sheet, row_no)
					)
			if not found:
				continue
			try:
				date = datetime.date(month[0], month[1], int(day))
			except (TypeError, ValueError):
				problems.append(_("{0}, row {1}: the date cannot be read").format(sheet, row_no))
				continue
			entries += [{**entry, "date": date} for entry in found]
	return entries, problems


def read_workbook(content) -> dict:
	values, formulas = _load(content)
	try:
		items, item_problems = _read_items(values, formulas)
		entries, problems = _read_production(values)
	finally:
		values.close()
		formulas.close()
	return {"items": items, "production": entries, "problems": item_problems + problems}


def _existing_items(company: str) -> dict[str, dict]:
	return {
		clean(i.item_name).lower(): i
		for i in frappe.get_all(
			"Trader Stock Item",
			filters={"company": company},
			fields=["name", "item_name", "opening_date"],
			limit=0,
		)
	}


def _plan(company: str, content) -> dict:
	"""What is in the workbook and not in Kordalo yet."""
	data = read_workbook(content)
	existing = _existing_items(company)
	recorded = {
		(m.stock_item, m.posting_date)
		for m in frappe.get_all(
			"Trader Stock Movement",
			filters={"company": company},
			fields=["stock_item", "posting_date"],
			limit=0,
		)
	}
	last_day = getdate(today())
	new_items, movements, skipped, future = [], [], 0, 0
	for item in data["items"]:
		known = existing.get(item["item_name"].lower())
		if not known:
			new_items.append(item)
		for move in item["movements"]:
			if move["date"] > last_day:
				future += 1
			elif known and (
				(known.name, move["date"]) in recorded or move["date"] < getdate(known.opening_date)
			):
				skipped += 1
			else:
				movements.append((item["item_name"], move))
	made = {
		(e.production_process, e.posting_date)
		for e in frappe.get_all(
			"Trader Production Entry",
			filters={"company": company},
			fields=["production_process", "posting_date"],
			limit=0,
		)
	}
	processes = production.standard_processes(company)
	entries = [e for e in data["production"] if (processes.get(e["process"]), e["date"]) not in made]
	skipped += len(data["production"]) - len(entries)
	future += sum(1 for e in entries if e["date"] > last_day)
	entries = [e for e in entries if e["date"] <= last_day]
	return {
		**data,
		"new_items": new_items,
		"new_movements": movements,
		"new_production": entries,
		"skipped": skipped,
		"future": future,
	}


def _summary(plan: dict) -> dict:
	days = sorted(move["date"] for _name, move in plan["new_movements"])
	packing = {p["process_name"] for p in production.DEFAULT_PROCESSES if p.get("kind") == "Packing"}
	return {
		"items": len(plan["items"]),
		"new_items": len(plan["new_items"]),
		"movements": len(plan["new_movements"]),
		"from_date": str(days[0]) if days else None,
		"to_date": str(days[-1]) if days else None,
		"production": len(plan["new_production"]),
		"skipped": plan["skipped"],
		"future": plan["future"],
		"corrections": [
			f"{name} ({move['date']:%d-%m-%Y}: {move['correction']:+g})"
			for name, move in plan["new_movements"]
			if move["correction"]
		],
		"negative": [f"{i['item_name']} ({i['closing']:g})" for i in plan["items"] if i["closing"] < 0],
		"no_weight": [i["item_name"] for i in plan["items"] if not i["pack_weight"]],
		"pieces": [i["item_name"] for i in plan["new_items"] if i["weight_unit"] == "Pieces"],
		"unfinished": [
			f"{e['process']} ({e['date']:%d-%m-%Y}: {e['input']:g} kg)"
			for e in plan["new_production"]
			if not e["output"] and not e["extra"] and e["process"] not in packing
		],
		"problems": plan["problems"],
	}


def preview(company: str, content) -> dict:
	return _summary(_plan(company, content))


def import_workbook(company: str, content) -> dict:
	"""Everything in one transaction: if any row fails, nothing is saved."""
	plan = _plan(company, content)
	for item in plan["new_items"]:
		doc = frappe.new_doc("Trader Stock Item")
		doc.update({k: v for k, v in item.items() if k not in ("movements", "closing")})
		doc.company = company
		doc.insert()
	names = {key: item.name for key, item in _existing_items(company).items()}
	for item_name, move in plan["new_movements"]:
		doc = frappe.new_doc("Trader Stock Movement")
		doc.update(
			{
				"company": company,
				"stock_item": names[item_name.lower()],
				"posting_date": move["date"],
				"issued": move["issued"],
				"received": move["received"],
				"correction": move["correction"],
			}
		)
		doc.insert()
	processes = production.ensure_processes(company)
	for entry in plan["new_production"]:
		production.save_entry(
			company,
			{
				"production_process": processes[entry["process"]],
				"posting_date": entry["date"],
				"input_qty": entry["input"],
				"output_qty": entry["output"],
				"extra_qty": entry["extra"],
			},
		)
	return _summary(plan)
