"""Keep Kordalo's left column to what a trading business uses.

Kordalo offers a dozen areas in its column of icons; shops need Setup, Accounts, Selling, Buying
and Stock. The rest are hidden for everyone through the site's own arrangement of the column (the
"site layer", which updates never overwrite). It is applied once per site: if someone later shows
an area again from the desk, it stays shown. Set `kordalo_full_menu` in the site config to skip it.
"""

import frappe

APP = "kordalo"
SHOWN = ("Setup", "Accounts", "Selling", "Buying", "Stock")
# Only these are hidden, so areas other apps add (e.g. Trader Desk) stay.
HIDDEN = ("Manufacturing", "Projects", "Assets", "Quality", "CRM", "Support", "Portal")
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
		if entry.get("link_type") == "Sidebar" and entry.get("link_to") in HIDDEN:
			row["hidden"] = 1
		rows.append(row)
	rail = _save_layer(APP, rows, user=None, require_visible=False)
	frappe.db.set_default(DONE_FLAG, 1)
	return [entry.get("link_to") for entry in rail if not entry.get("hidden")]


def include_new_areas() -> list[str]:
	"""Add areas that appeared since the site's arrangement was saved (e.g. Trader Desk).

	The site's arrangement lists every entry, so an area an app adds later would otherwise never
	show. Existing rows keep their order and their hidden/shown choice; new ones are appended shown.
	"""
	if APP not in frappe.get_installed_apps():
		return []
	from frappe.desk.doctype.dock.dock import _save_layer, dock_key, get_app_base, get_site_dock

	saved = get_site_dock(APP)
	if not saved:
		return []
	known = {dock_key(row) for row in saved}
	new = [entry for entry in get_app_base(APP) if dock_key(entry) not in known]
	if not new:
		return []
	rows = [{field: row.get(field) for field in ("link_type", "link_to", "url", "hidden")} for row in saved]
	rows += [{field: entry.get(field) for field in ("link_type", "link_to", "url")} for entry in new]
	_save_layer(APP, rows, user=None, require_visible=False)
	return [entry.get("link_to") or entry.get("url") for entry in new]


def after_migrate() -> None:
	try:
		include_new_areas()
		simplify_desk()
	except Exception:
		# Never let a cosmetic step break an update.
		frappe.log_error(title="Could not simplify the Kordalo menu")
