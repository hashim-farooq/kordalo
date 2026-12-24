import os
import subprocess
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils.password import check_password

from kordalo_control import api, bench, provision, remote
from kordalo_control.roles import ROLE_PRESETS
from kordalo_control.run_remote import RESULT_MARKER

ROOT_PASSWORD = "root-secret-for-tests"
OWNER_PASSWORD = "owner-pass-123"
TEST_USERS = ("kc-trader@example.com",)


def client_site(subdomain: str = "kctest-acme", **values):
	return frappe.get_doc(
		{
			"doctype": "Client Site",
			"company_name": "Acme Dry Fruits & Co.",
			"subdomain": subdomain,
			"country": "Pakistan",
			"currency": "PKR",
			"fy_start_month": "July",
			"trader_desk": 1,
			"pos": 1,
			"owner_full_name": "Talha Butt",
			"owner_email": "Talha@Example.com",
			"owner_password": OWNER_PASSWORD,
			**values,
		}
	)


def insert_site(subdomain: str = "kctest-acme", **values):
	with patch("kordalo_control.provision.enqueue_provision") as enqueue:
		doc = client_site(subdomain, **values).insert()
	return doc, enqueue


class TestClientSite(IntegrationTestCase):
	def tearDown(self):
		for name in frappe.get_all("Client Site", filters={"name": ["like", "kctest-%"]}, pluck="name"):
			frappe.delete_doc("Client Site", name, force=True)
		for name in frappe.get_all("Client Site", filters={"name": "old.localhost"}, pluck="name"):
			frappe.delete_doc("Client Site", name, force=True)
		for user in TEST_USERS:
			if frappe.db.exists("User", user):
				frappe.delete_doc("User", user, force=True)
		frappe.db.commit()

	def test_new_site_is_validated(self):
		for values in (
			{"subdomain": "Bad Name!"},
			{"subdomain": "admin"},
			{"subdomain": "kctest-x", "owner_password": "short"},
			{"subdomain": "kctest-x", "owner_email": ""},
			{"subdomain": "kctest-x", "owner_email": "not-an-email"},
		):
			with self.subTest(values=values), self.assertRaises(frappe.ValidationError):
				insert_site(**values)

	def test_insert_queues_creation_and_keeps_the_password_encrypted(self):
		doc, enqueue = insert_site()
		self.assertEqual(doc.name, "kctest-acme.localhost")
		self.assertEqual(doc.status, "Queued")
		self.assertEqual(doc.owner_email, "talha@example.com")
		enqueue.assert_called_once_with(doc.name)
		stored = frappe.db.get_value("Client Site", doc.name, "owner_password")
		self.assertNotIn(OWNER_PASSWORD, stored or "")
		self.assertEqual(doc.get_password("owner_password"), OWNER_PASSWORD)

	def test_an_existing_site_name_cannot_be_reused(self):
		with patch(
			"kordalo_control.kordalo_control.doctype.client_site.client_site.site_exists", return_value=True
		):
			with self.assertRaises(frappe.ValidationError):
				insert_site()

	def _provision(self, doc, run=None, execute=None, root_password=ROOT_PASSWORD):
		calls = {"run": [], "execute": []}

		def fake_run(args, env=None, secrets=(), timeout=0):
			calls["run"].append((args, secrets))
			return run(args) if run else ""

		def fake_execute(site, function, kwargs=None, env=None, secrets=()):
			calls["execute"].append((site, function, kwargs, env))
			if execute:
				return execute(function, kwargs)
			if function == "complete_setup":
				return {"status": "ok", "companies": [kwargs["company_name"]]}
			if function == "setup_pos":
				return f"{kwargs['company']} POS"
			return {}

		environ = {"DB_ROOT_PASSWORD": root_password} if root_password else {}
		with (
			patch.dict(os.environ, environ, clear=False),
			patch("kordalo_control.provision.bench.site_exists", return_value=False),
			patch("kordalo_control.provision.bench.run", side_effect=fake_run),
			patch("kordalo_control.provision.bench.execute", side_effect=fake_execute),
			patch("kordalo_control.api.refresh_site"),
		):
			if not root_password:
				os.environ.pop("DB_ROOT_PASSWORD", None)
			provision.provision_site(doc.name)
		return calls, frappe.get_doc("Client Site", doc.name)

	def test_provisioning_creates_the_site_and_forgets_the_password(self):
		doc, _ = insert_site()
		calls, doc = self._provision(doc)

		self.assertEqual(doc.status, "Active", doc.provision_log)
		new_site, secrets = calls["run"][0]
		self.assertEqual(new_site[:2], ["new-site", "kctest-acme.localhost"])
		self.assertIn("trader_desk", new_site)
		self.assertIn(ROOT_PASSWORD, secrets)
		self.assertEqual([c[1] for c in calls["execute"]], ["complete_setup", "setup_pos", "upsert_user"])

		setup = calls["execute"][0][2]
		self.assertEqual((setup["fy_start_date"][5:], setup["fy_end_date"][5:]), ("07-01", "06-30"))
		self.assertEqual(setup["company_abbr"], "ADF")
		self.assertEqual(setup["timezone"], "Asia/Karachi")

		owner = calls["execute"][2]
		self.assertEqual(
			owner[2], {"email": "talha@example.com", "full_name": "Talha Butt", "preset": "Owner"}
		)
		self.assertEqual(owner[3], {"KORDALO_USER_PASSWORD": OWNER_PASSWORD})
		self.assertNotIn(OWNER_PASSWORD, str(owner[2]))

		self.assertEqual([(u.email, u.role_preset) for u in doc.users], [("talha@example.com", "Owner")])
		self.assertIsNone(doc.get_password("owner_password", raise_exception=False))
		self.assertNotIn(ROOT_PASSWORD, doc.provision_log)
		self.assertTrue(doc.provisioned_on)

	def test_a_failure_is_logged_and_can_be_retried(self):
		doc, _ = insert_site()

		def fail(args):
			raise bench.BenchError("Database error: disk full")

		_, doc = self._provision(doc, run=fail)
		self.assertEqual(doc.status, "Failed")
		self.assertIn("FAILED: Database error: disk full", doc.provision_log)
		self.assertEqual(doc.get_password("owner_password"), OWNER_PASSWORD)

		with patch("kordalo_control.provision.enqueue_provision") as enqueue:
			api.retry(doc.name)
		enqueue.assert_called_once_with(doc.name)
		self.assertEqual(frappe.db.get_value("Client Site", doc.name, "status"), "Queued")

		_, doc = self._provision(doc)
		self.assertEqual(doc.status, "Active", doc.provision_log)

	def test_a_worker_without_the_root_password_refuses(self):
		doc, _ = insert_site()
		calls, doc = self._provision(doc, root_password=None)
		self.assertEqual(doc.status, "Failed")
		self.assertIn("provisioner", doc.provision_log)
		self.assertEqual(calls["run"], [])

	def test_fiscal_year_abbreviation_and_timezone(self):
		self.assertEqual(provision.fiscal_year("July", "2026-12-02"), ("2026-07-01", "2027-06-30"))
		self.assertEqual(provision.fiscal_year("July", "2026-03-01"), ("2025-07-01", "2026-06-30"))
		self.assertEqual(provision.fiscal_year("January", "2026-03-01"), ("2026-01-01", "2026-12-31"))
		self.assertEqual(provision.abbreviation("Butt Dry Fruits & Co."), "BDF")
		self.assertEqual(provision.timezone_for("Pakistan"), "Asia/Karachi")

	def test_import_existing_sites(self):
		with patch(
			"kordalo_control.api.bench.hosted_sites", return_value=[frappe.local.site, "old.localhost"]
		):
			self.assertEqual(api.import_existing_sites(), ["old.localhost"])
			self.assertEqual(api.import_existing_sites(), [])
		doc = frappe.get_doc("Client Site", "old.localhost")
		self.assertEqual((doc.status, doc.subdomain, doc.company_name), ("Active", "old", "Old"))

	def test_tls_is_only_confirmed_for_hosted_sites_and_only_to_caddy(self):
		site = frappe.local.site
		try:
			frappe.local.request_ip = "172.18.0.5"
			self.assertEqual(api.tls_allowed(site), "ok")
			for domain in ("missing.localhost", "../etc", "", None):
				with self.subTest(domain=domain), self.assertRaises(frappe.DoesNotExistError):
					api.tls_allowed(domain)
			frappe.local.request_ip = "8.8.8.8"
			with self.assertRaises(frappe.PermissionError):
				api.tls_allowed(site)
		finally:
			frappe.local.request_ip = None


class TestRemote(IntegrationTestCase):
	"""remote.* runs on a client site; here it runs on the test site itself."""

	def tearDown(self):
		for user in TEST_USERS:
			if frappe.db.exists("User", user):
				frappe.delete_doc("User", user, force=True)
		frappe.db.commit()

	def test_every_preset_role_exists(self):
		for preset, roles in ROLE_PRESETS.items():
			for role in roles:
				with self.subTest(preset=preset, role=role):
					self.assertTrue(frappe.db.exists("Role", role))

	def test_users_get_the_preset_roles_and_password(self):
		email = TEST_USERS[0]
		with patch.dict(os.environ, {remote.PASSWORD_ENV: "trader-pass-1"}):
			result = remote.upsert_user(email, "Kc Trader", "Trader")
		self.assertEqual(result["roles"], sorted(ROLE_PRESETS["Trader"]))
		self.assertEqual(check_password(email, "trader-pass-1"), email)

		remote.upsert_user(email, "Kc Trader", "Cashier")
		roles = set(frappe.get_roles(email))
		self.assertIn("Sales User", roles)
		self.assertNotIn("Purchase User", roles)

		with patch.dict(os.environ, {remote.PASSWORD_ENV: "another-pass-2"}):
			remote.set_password(email)
		self.assertEqual(check_password(email, "another-pass-2"), email)

		remote.set_enabled(email, 0)
		self.assertEqual(frappe.db.get_value("User", email, "enabled"), 0)

		for protected in ("Administrator", "Guest"):
			with self.subTest(user=protected), self.assertRaises(frappe.ValidationError):
				remote.upsert_user(protected, "x", "Owner")

	def test_cashiers_can_run_the_till(self):
		email = TEST_USERS[0]
		remote.upsert_user(email, "Kc Cashier", "Cashier")
		for doctype in remote.TILL_DOCTYPES:
			for right in ("create", "submit"):
				with self.subTest(doctype=doctype, right=right):
					self.assertTrue(frappe.has_permission(doctype, right, user=email))
		self.assertTrue(frappe.has_permission("Sales Invoice", "create", user=email))

	def test_stats(self):
		stats = remote.stats()
		self.assertEqual(
			set(stats), {"setup_complete", "companies", "users", "last_active", "help_questions"}
		)
		self.assertTrue(stats["companies"])
		self.assertNotIn("Administrator", [u["email"] for u in stats["users"]])

	def test_help_questions_are_the_unanswered_ones_without_who_asked(self):
		frappe.db.delete("Help Question")

		def question(text, outcome="Answered", feedback="", days_ago=0):
			doc = frappe.get_doc(
				{"doctype": "Help Question", "question": text, "outcome": outcome, "feedback": feedback}
			).insert(ignore_permissions=True)
			if days_ago:
				when = frappe.utils.add_days(frappe.utils.now_datetime(), -days_ago)
				frappe.db.set_value("Help Question", doc.name, "creation", when, update_modified=False)
			return doc.name

		question("answered fine")
		not_covered = question("send offers on whatsapp", "Not covered")
		needs = question("change fiscal year", "Needs someone else")
		thumbs_down = question("record a sale", feedback="Not helpful")
		needs_thumbs_down = question("cancel an invoice", "Needs someone else", feedback="Not helpful")
		question("too old", "Not covered", days_ago=remote.HELP_QUESTION_DAYS + 1)

		rows = remote.help_questions()
		# "Needs someone else" is about permissions inside the business: it stays on the site.
		# ...unless its answer got a thumbs down.
		self.assertEqual({r["name"] for r in rows}, {not_covered, thumbs_down, needs_thumbs_down})
		self.assertNotIn(needs, {r["name"] for r in rows})
		for row in rows:
			self.assertNotIn("owner", row)
			self.assertIsInstance(row["creation"], str)
		self.assertEqual(len(remote.stats()["help_questions"]), 3)
		frappe.db.delete("Help Question")


class TestHelpGaps(IntegrationTestCase):
	"""Unanswered Help questions collected from client sites into the admin panel."""

	def tearDown(self):
		frappe.db.delete("Help Gap")
		for name in frappe.get_all("Client Site", filters={"name": ["like", "kctest-%"]}, pluck="name"):
			frappe.delete_doc("Client Site", name, force=True)
		frappe.db.commit()

	def gaps(self, site):
		return frappe.get_all(
			"Help Gap",
			filters={"client_site": site},
			fields=[
				"name",
				"remote_id",
				"question",
				"outcome",
				"feedback",
				"feedback_note",
				"status",
				"asked_on",
			],
			order_by="remote_id asc",
		)

	def test_refresh_collects_the_unanswered_questions(self):
		doc, _ = insert_site("kctest-gaps")
		stats = {
			"companies": ["Acme"],
			"users": [],
			"help_questions": [
				{
					"name": "q1",
					"question": "send offers on whatsapp",
					"outcome": "Not covered",
					"feedback": "",
					"feedback_note": "",
					"screen": "Customer list",
					"screen_error": "",
					"creation": "2026-12-20 10:00:00",
				}
			],
		}
		with (
			patch("kordalo_control.api.bench.site_exists", return_value=True),
			patch("kordalo_control.api.bench.execute", return_value=stats),
		):
			api.refresh_site(doc.name)
		[gap] = self.gaps(doc.name)
		self.assertEqual(
			(gap.remote_id, gap.question, gap.outcome, gap.status),
			("q1", "send offers on whatsapp", "Not covered", "Open"),
		)
		self.assertEqual(str(gap.asked_on), "2026-12-20 10:00:00")

	def test_known_questions_are_updated_and_keep_their_status(self):
		doc, _ = insert_site("kctest-gaps2")
		first = [
			{
				"name": "q1",
				"question": "record a sale",
				"outcome": "Answered",
				"feedback": "",
				"creation": "2026-12-20 10:00:00",
			}
		]
		self.assertEqual(api.store_help_questions(doc.name, first), 1)
		[gap] = self.gaps(doc.name)
		frappe.db.set_value("Help Gap", gap.name, "status", "Done")

		later = [
			{**first[0], "feedback": "Not helpful", "feedback_note": "I wanted the POS"},
			{"name": "q2", "question": "x", "outcome": "<script>", "feedback": "maybe"},
			{"question": "no id, skipped"},
			"not a dict",
		]
		self.assertEqual(api.store_help_questions(doc.name, later), 1)
		q1, q2 = self.gaps(doc.name)
		self.assertEqual(
			(q1.feedback, q1.feedback_note, q1.status), ("Not helpful", "I wanted the POS", "Done")
		)
		self.assertEqual((q2.outcome, q2.feedback), ("", ""))
		self.assertEqual(api.store_help_questions(doc.name, "not a list"), 0)

	def test_text_from_client_sites_is_stored_as_plain_text(self):
		doc, _ = insert_site("kctest-gaps4")
		row = {
			"name": "q1",
			"question": "<b>record</b> a sale",
			"outcome": "Not covered",
			"creation": "2026-12-20 10:00:00",
		}
		api.store_help_questions(doc.name, [row])
		# The update path (feedback given later) bypasses Frappe's own cleaning.
		api.store_help_questions(
			doc.name,
			[{**row, "feedback": "Not helpful", "feedback_note": '<img src=x onerror="alert(1)">bad'}],
		)
		[gap] = self.gaps(doc.name)
		for value in (gap.question, gap.feedback_note):
			self.assertNotIn("<", value)
			self.assertNotIn(">", value)
		self.assertIn("record", gap.question)
		self.assertIn("bad", gap.feedback_note)

	def test_old_help_gaps_are_deleted(self):
		doc, _ = insert_site("kctest-gaps3")
		api.store_help_questions(
			doc.name, [{"name": "old", "question": "old"}, {"name": "new", "question": "new"}]
		)
		old = frappe.db.get_value("Help Gap", {"remote_id": "old"})
		long_ago = frappe.utils.add_days(frappe.utils.now_datetime(), -(api.HELP_GAP_RETENTION_DAYS + 1))
		frappe.db.set_value("Help Gap", old, "creation", long_ago, update_modified=False)
		api.delete_old_help_gaps()
		self.assertEqual([g.remote_id for g in self.gaps(doc.name)], ["new"])

	def test_deleting_a_deleted_sites_record_takes_its_help_gaps(self):
		doc, _ = insert_site("kctest-gaps5")
		api.store_help_questions(doc.name, [{"name": "q1", "question": "x", "outcome": "Not covered"}])
		doc.db_set("status", "Deleted")
		frappe.delete_doc("Client Site", doc.name)  # not forced: links are checked
		self.assertFalse(frappe.db.exists("Client Site", doc.name))
		self.assertFalse(frappe.db.exists("Help Gap", {"client_site": doc.name}))

	def test_only_system_managers_see_help_gaps(self):
		self.assertTrue(frappe.has_permission("Help Gap", "read", user="Administrator"))
		self.assertFalse(frappe.has_permission("Help Gap", "read", user="kc-nobody@example.com"))


class TestBench(IntegrationTestCase):
	def test_execute_reads_the_result_and_hides_secrets(self):
		site = frappe.local.site
		ok = subprocess.CompletedProcess([], 0, stdout=f'noise\n{RESULT_MARKER}{{"a": 1}}\n', stderr="")
		with patch("kordalo_control.bench.subprocess.run", return_value=ok) as run:
			self.assertEqual(bench.execute(site, "stats", env={"X": "1"}), {"a": 1})
		command = run.call_args.args[0]
		self.assertEqual(command[1:4], ["-m", "kordalo_control.run_remote", site])
		self.assertEqual(run.call_args.kwargs["env"]["X"], "1")

		failed = subprocess.CompletedProcess([], 1, stdout="", stderr="Access denied for root:s3cret")
		with patch("kordalo_control.bench.subprocess.run", return_value=failed):
			with self.assertRaises(bench.BenchError) as raised:
				bench.run(["--site", site, "migrate"], secrets=("s3cret",))
		self.assertNotIn("s3cret", str(raised.exception))

		with self.assertRaises(bench.BenchError):
			bench.execute("missing.localhost", "stats")
