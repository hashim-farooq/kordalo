import os
from unittest.mock import patch

import frappe
from frappe.desk.doctype.dock.dock import resolve_app_dock
from frappe.tests import IntegrationTestCase

import kordalo_help
from kordalo_help import desk
from kordalo_help.hooks import app_include_css, app_include_js


class TestSimpleDesk(IntegrationTestCase):
	def test_only_the_trading_areas_stay_in_the_left_column(self):
		shown = desk.simplify_desk(force=True)
		self.assertEqual(shown[: len(desk.SHOWN)], list(desk.SHOWN))
		visible = [e["link_to"] for e in resolve_app_dock("kordalo") if not e.get("hidden")]
		self.assertEqual(visible[: len(desk.SHOWN)], list(desk.SHOWN))
		for area in desk.HIDDEN:
			self.assertNotIn(area, visible)
		if "trader_desk" in frappe.get_installed_apps():
			self.assertIn("Trader Desk", visible)  # areas other apps add are not hidden

	def test_areas_added_later_are_shown_on_already_arranged_sites(self):
		from frappe.desk.doctype.dock.dock import _save_layer, get_app_base

		base = get_app_base("kordalo")
		if len(base) < 2:
			self.skipTest("needs a mounted companion area")
		# A site arranged before the last area existed (e.g. before Trader Desk was added).
		rows = [{f: e.get(f) for f in ("link_type", "link_to", "url")} for e in base[:-1]]
		_save_layer("kordalo", rows, user=None, require_visible=False)
		self.assertNotIn(base[-1]["link_to"], [e["link_to"] for e in resolve_app_dock("kordalo")])

		self.assertEqual(desk.include_new_areas(), [base[-1]["link_to"]])
		visible = [e["link_to"] for e in resolve_app_dock("kordalo") if not e.get("hidden")]
		self.assertIn(base[-1]["link_to"], visible)
		self.assertEqual(desk.include_new_areas(), [])
		desk.simplify_desk(force=True)

	def test_it_runs_once_and_can_be_switched_off(self):
		desk.simplify_desk(force=True)
		self.assertEqual(desk.simplify_desk(), [])  # already done: a later "show" by a person sticks
		with patch.dict(frappe.conf, {"kordalo_full_menu": 1}):
			self.assertEqual(desk.simplify_desk(force=True), [])

	def test_the_help_tab_ships_on_every_desk_page(self):
		public = os.path.join(os.path.dirname(kordalo_help.__file__), "public")
		for path in (*app_include_js, *app_include_css):
			self.assertTrue(path.startswith("/assets/kordalo_help/"), path)
			self.assertTrue(
				os.path.isfile(os.path.join(public, path.removeprefix("/assets/kordalo_help/"))), path
			)
