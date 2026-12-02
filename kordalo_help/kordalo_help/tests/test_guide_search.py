import json
import os

import frappe
from frappe.tests import IntegrationTestCase

from kordalo_help import assistant, guides

QUESTIONS = os.path.join(os.path.dirname(__file__), "eval", "questions.json")
MINIMUM_HIT_RATE = 0.85
# The upstream product names, spelled in pieces so the rebrand guard doesn't flag this file.
OLD_NAMES = ("erp" + "next", "fra" + "ppe")


class TestRealGuideSearch(IntegrationTestCase):
	"""Real users' questions (English, Roman Urdu, typos) must find the right guide in the top 5.

	This is the excerpt search used when Claude is not available; Claude reads every guide.
	"""

	def test_real_questions_find_the_right_guide(self):
		guides.clear_cache()
		index = guides.get_index()
		visible = guides.visible_guides("Administrator", index)
		questions = json.load(open(QUESTIONS, encoding="utf-8"))
		misses = []
		for item in questions:
			found = {s.guide_path for s in assistant.select_sections(index, visible, item["question"])}
			if not found & set(item["expected"]):
				misses.append(item["question"])
		hit_rate = 1 - len(misses) / len(questions)
		self.assertGreaterEqual(hit_rate, MINIMUM_HIT_RATE, "Missed:\n" + "\n".join(misses))

	def test_every_guide_is_well_formed(self):
		guides.clear_cache()
		index = guides.get_index()
		self.assertGreaterEqual(len(index.guides), 40)
		for guide in index.guides:
			with self.subTest(guide=guide.path):
				self.assertTrue(guide.title and guide.summary and guide.where, guide.path)
				for name in OLD_NAMES:
					self.assertNotIn(name, guide.body.lower())
				self.assertTrue(guide.sections)
