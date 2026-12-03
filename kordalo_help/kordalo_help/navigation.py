"""Check the "where to click" paths written in the guides against the site's real navigation.

Kordalo's navigation is data: the dock (the column of icons on the left) opens a sidebar, whose
items are links or sections (e.g. "Reports") holding more links. Trader Desk paths name its tabs
and buttons; search-bar hints name a list, form, report or page. Used by the tests so a guide can
never send people to a menu that does not exist.
"""

import os
import re

import frappe

from kordalo_help.guides import Guide

ARROW = re.compile(r"\s*→\s*")
BOLD = re.compile(r"\*\*(.+?)\*\*")
SEARCH_HINT = re.compile(r"type `([^`]+)` in the search bar", re.I)
KORDALO_PATH = re.compile(r"Kordalo\s*→\s*(.+?)(?:[.,;]\s|, or |\. |$)")
TRADER_DESK_PATH = re.compile(r"Trader Desk\s*→\s*(.+?)(?:[.;]\s|$)")


def dock() -> dict[str, str]:
	"""What people see in Kordalo's left column: icon title -> sidebar name (hidden areas left out)."""
	from frappe.desk.doctype.dock.dock import resolve_app_dock

	return {
		entry.get("title") or entry.get("link_to"): entry.get("link_to")
		for entry in resolve_app_dock("kordalo")
		if entry.get("link_type") == "Sidebar" and not entry.get("hidden")
	}


def sidebar(name: str) -> dict[str, set[str]]:
	"""Top-level labels (key "") and each section's labels (key = section label)."""
	items = frappe.get_all(
		"Sidebar Item",
		filters={"parenttype": "Sidebar", "parent": name, "hidden": 0},
		fields=["label", "type", "child"],
		order_by="idx asc",
	)
	tree: dict[str, set[str]] = {"": set()}
	section = ""
	for item in items:
		if item.type == "Section Break":
			section = item.label
			tree.setdefault(section, set())
			tree[""].add(item.label)
		elif item.child and section:
			tree[section].add(item.label)
		else:
			section = ""
			tree[""].add(item.label)
	return tree


def steps(path_text: str) -> list[str]:
	"""Bold labels of each "A → B → C" step (the first bold label in each step)."""
	labels = []
	for part in ARROW.split(path_text):
		match = BOLD.search(part)
		if not match:
			break
		labels.append(match.group(1).strip())
	return labels


CHAIN = re.compile(r"\*\*[^*\n]+?\*\*(?:\s*\([^)\n]*\))?(?:\s*→\s*\*\*[^*\n]+?\*\*(?:\s*\([^)\n]*\))?)+")


def kordalo_paths(guide: Guide, docks: dict[str, str] | None = None) -> list[list[str]]:
	"""Every "**A** → **B** → …" chain that starts at a dock icon, wherever it is written."""
	docks = docks if docks is not None else dock()
	text = guide.where + "\n" + guide.body
	paths = []
	for match in CHAIN.finditer(text):
		if re.search(r"Trader Desk\s*→\s*$", text[max(0, match.start() - 20) : match.start()]):
			continue  # Trader Desk's own tabs (e.g. its Setup tab), checked separately
		# Drop notes in brackets after a label, e.g. "**Selling** (in the column of icons on the left)".
		chain = re.sub(r"(\*\*)\s*\([^)]*\)", r"\1", match.group(0))
		labels = [m.group(1).strip() for m in BOLD.finditer(chain)]
		if labels and labels[0] in docks:
			paths.append(labels)
	return paths


def check_kordalo_path(labels: list[str], docks: dict[str, str], sidebars: dict) -> str | None:
	"""None if the path exists, else what is wrong."""
	first = labels[0]
	if first not in docks:
		return f"no icon called {first!r} in the left column (have: {', '.join(sorted(docks))})"
	tree = sidebars.setdefault(docks[first], sidebar(docks[first]))
	if len(labels) < 2:
		return None
	second = labels[1]
	if second not in tree[""]:
		return f"{first} has no {second!r} in its sidebar"
	if len(labels) >= 3 and second in tree and tree[second] and labels[2] not in tree[second]:
		return f"{first} → {second} has no {labels[2]!r}"
	return None


def search_hints(guide: Guide) -> list[str]:
	return SEARCH_HINT.findall(guide.where + "\n" + guide.body)


def check_search_hint(hint: str) -> str | None:
	"""A search-bar hint must name a real list ("X List"), new form ("New X"), report, page or doctype."""
	name = re.sub(r"^New ", "", re.sub(r" (List|Tree|Report)$", "", hint.strip()))
	for doctype in ("DocType", "Report", "Page"):
		if frappe.db.exists(doctype, name):
			return None
	if frappe.db.exists("Page", {"title": name}) or frappe.db.exists("Report", {"report_name": name}):
		return None
	return f"nothing called {name!r} to find from the search bar"


def trader_desk_labels() -> str:
	import trader_desk

	path = os.path.join(
		os.path.dirname(trader_desk.__file__), "trader_desk", "page", "trader_desk", "trader_desk.js"
	)
	with open(path, encoding="utf-8") as handle:
		return handle.read()


def check_trader_desk_path(labels: list[str], source: str) -> str | None:
	for label in labels:
		if f'"{label}"' not in source and f"'{label}'" not in source and f">{label}<" not in source:
			return f"Trader Desk has no {label!r}"
	return None


def create_menu_paths(guide: Guide) -> list[str]:
	"""Items named in "**Create** → **X**" (the Create menu on a saved form)."""
	text = guide.where + "\n" + guide.body
	return [m.group(1).strip() for m in re.finditer(r"\*\*Create\*\*\s*→\s*\*\*(.+?)\*\*", text)]


def ui_strings() -> str:
	"""All translatable strings in the Kordalo and Frappe desk JavaScript (button and menu labels)."""
	import kordalo

	roots = [os.path.dirname(kordalo.__file__), os.path.dirname(frappe.__file__)]
	chunks = []
	for root in roots:
		for folder, _dirs, files in os.walk(root):
			if "node_modules" in folder or "/tests" in folder:
				continue
			for name in files:
				if name.endswith(".js"):
					with open(os.path.join(folder, name), encoding="utf-8", errors="ignore") as handle:
						chunks.append(handle.read())
	return "\n".join(chunks)


def check_create_item(label: str, strings: str) -> str | None:
	if f'__("{label}")' in strings or f"__('{label}')" in strings:
		return None
	return f"no {label!r} button or menu item in Kordalo"
