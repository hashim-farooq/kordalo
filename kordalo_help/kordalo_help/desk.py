"""Keep Kordalo's left column to what a trading business uses.

Kordalo offers a dozen areas in its column of icons; shops need Setup, Accounts, Selling, Buying
and Stock. The rest are hidden for everyone through the site's own arrangement of the column (the
"site layer", which updates never overwrite). It is applied once per site: if someone later shows
an area again from the desk, it stays shown. Set `kordalo_full_menu` in the site config to skip it.
"""

import frappe

APP = "kordalo"
SHOWN = ("Setup", "Accounts", "Selling", "Buying", "Stock")
DONE_FLAG = "kordalo_help_desk_simplified"


def simplify_desk(force: bool = False) -> list[str]:
	"""Hide the areas a trading business doesn't use. Returns the areas left in the column."""
	if frappe.conf.get("kordalo_full_menu") or APP not in frappe.get_installed_apps():
		return []
	if frappe.db.get_default(DONE_FLAG) and not force:
		return []

	from frappe.desk.doctype.dock.dock import _save_layer, get_app_base

	rows = []
	for entry in get_app_base(APP):
		row = {field: entry.get(field) for field in ("link_type", "link_to", "url")}
		if not (entry.get("link_type") == "Sidebar" and entry.get("link_to") in SHOWN):
			row["hidden"] = 1
		rows.append(row)
	rail = _save_layer(APP, rows, user=None, require_visible=False)
	frappe.db.set_default(DONE_FLAG, 1)
	return [entry.get("link_to") for entry in rail if not entry.get("hidden")]


def after_migrate() -> None:
	try:
		simplify_desk()
	except Exception:
		# Never let a cosmetic step break an update.
		frappe.log_error(title="Could not simplify the Kordalo menu")
