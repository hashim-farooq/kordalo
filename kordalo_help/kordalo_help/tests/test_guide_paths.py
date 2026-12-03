from frappe.tests import IntegrationTestCase

from kordalo_help import guides, navigation


class TestGuidePaths(IntegrationTestCase):
	"""Every "where to click" in the guides must exist in the real navigation of this site."""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		guides.clear_cache()
		cls.index = guides.get_index()
		cls.docks = navigation.dock()

	def test_menu_paths_exist(self):
		sidebars, wrong, checked = {}, [], 0
		for guide in self.index.guides:
			for labels in navigation.kordalo_paths(guide, self.docks):
				checked += 1
				if error := navigation.check_kordalo_path(labels, self.docks, sidebars):
					wrong.append(f"{guide.path}: {' → '.join(labels)}: {error}")
		self.assertGreater(checked, 30)
		self.assertEqual(wrong, [])

	def test_trader_desk_tabs_and_buttons_exist(self):
		source, wrong = navigation.trader_desk_labels(), []
		for guide in self.index.guides:
			for match in navigation.TRADER_DESK_PATH.finditer(guide.where + "\n" + guide.body):
				labels = navigation.steps(match.group(1))
				if labels and (error := navigation.check_trader_desk_path(labels, source)):
					wrong.append(f"{guide.path}: {error}")
		self.assertEqual(wrong, [])

	def test_search_bar_hints_find_something(self):
		wrong = [
			f"{guide.path}: `{hint}`: {error}"
			for guide in self.index.guides
			for hint in navigation.search_hints(guide)
			if (error := navigation.check_search_hint(hint))
		]
		self.assertEqual(wrong, [])

	def test_create_menu_items_exist(self):
		strings, wrong = navigation.ui_strings(), []
		for guide in self.index.guides:
			for label in navigation.create_menu_paths(guide):
				if error := navigation.check_create_item(label, strings):
					wrong.append(f"{guide.path}: {error}")
		self.assertEqual(wrong, [])

	def test_the_checker_catches_wrong_paths(self):
		sidebars = {}
		self.assertIsNotNone(navigation.check_kordalo_path(["Nowhere"], self.docks, sidebars))
		self.assertIsNotNone(navigation.check_kordalo_path(["Selling", "Nonsense"], self.docks, sidebars))
		self.assertIsNotNone(
			navigation.check_kordalo_path(["Accounts", "Reports", "Nonsense Report"], self.docks, sidebars)
		)
		self.assertIsNone(
			navigation.check_kordalo_path(["Selling", "POS", "POS Profile"], self.docks, sidebars)
		)
		self.assertIsNotNone(navigation.check_search_hint("Nonsense List"))
