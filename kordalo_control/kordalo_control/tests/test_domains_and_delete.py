import os
import tempfile
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from kordalo_control import api, domains, provision
from kordalo_control.tests.test_kordalo_control import insert_site

ROOT_PASSWORD = "root-secret-for-tests"


class TestCustomDomainsAndDelete(IntegrationTestCase):
	def setUp(self):
		self.sites = tempfile.mkdtemp(prefix="kc-sites-")
		self.patches = [
			patch("kordalo_control.bench.sites_path", return_value=self.sites),
			# Client sites exist on this server; the clients' own domains are not sites.
			patch(
				"kordalo_control.bench.site_exists", side_effect=lambda name: str(name).endswith(".localhost")
			),
			patch("kordalo_control.api.bench.run", return_value=""),
			patch.dict(frappe.conf, {"server_ip": "203.0.113.7"}),
		]
		for p in self.patches:
			p.start()
		self.doc, _ = insert_site("kctest-dom")
		self.doc.db_set("status", "Active")

	def tearDown(self):
		for p in reversed(self.patches):
			p.stop()
		for name in frappe.get_all("Client Site", filters={"name": ["like", "kctest-%"]}, pluck="name"):
			frappe.db.delete("Client Site Domain", {"parent": name})
			frappe.db.delete("Client Site", {"name": name})
		frappe.db.commit()

	def read_map(self) -> str:
		with open(os.path.join(self.sites, domains.MAP_FILE)) as handle:
			return handle.read()

	def test_domains_are_cleaned_and_checked(self):
		self.assertEqual(domains.normalize(" HTTPS://www.Shop.PK/login?x=1 "), "www.shop.pk")
		for bad in (
			"shop",
			"shop..pk",
			"-shop.pk",
			"kctest-x.localhost",
			"localhost",
			"a" * 300 + ".pk",
			"shop.pk;evil",
		):
			with self.subTest(domain=bad), self.assertRaises(frappe.ValidationError):
				domains.validate(bad, self.doc.name)

	def test_adding_a_domain_maps_it_and_allows_https(self):
		with patch(
			"kordalo_control.domains.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("203.0.113.7", 443))]
		):
			result = api.add_domain(self.doc.name, "Shop-Own.PK", is_primary=1)
		self.assertEqual(result, {"domain": "shop-own.pk", "points_here": True, "server_ip": "203.0.113.7"})
		self.assertIn("shop-own.pk kctest-dom.localhost;", self.read_map())
		row = frappe.get_doc("Client Site", self.doc.name).custom_domains[0]
		self.assertEqual((row.domain, row.is_primary, row.dns_status), ("shop-own.pk", 1, "Points here"))
		api.bench.run.assert_called_with(
			["--site", "kctest-dom.localhost", "set-config", "host_name", "https://shop-own.pk"]
		)

		frappe.local.request_ip = "172.18.0.5"
		try:
			self.assertEqual(api.tls_allowed("shop-own.pk"), "ok")
			with self.assertRaises(frappe.DoesNotExistError):
				api.tls_allowed("not-ours.pk")
		finally:
			frappe.local.request_ip = None

		other, _ = insert_site("kctest-other")
		other.db_set("status", "Active")
		with self.assertRaises(frappe.ValidationError):
			api.add_domain(other.name, "shop-own.pk")

		api.remove_domain(self.doc.name, "shop-own.pk")
		self.assertNotIn("shop-own.pk", self.read_map())
		api.bench.run.assert_called_with(
			["--site", "kctest-dom.localhost", "set-config", "host_name", "https://kctest-dom.localhost"]
		)

	def test_waiting_for_dns_until_it_points_here(self):
		with patch("kordalo_control.domains.socket.getaddrinfo", side_effect=OSError):
			result = api.add_domain(self.doc.name, "not-yet.pk")
		self.assertFalse(result["points_here"])
		self.assertEqual(
			frappe.get_doc("Client Site", self.doc.name).custom_domains[0].dns_status, "Waiting for DNS"
		)

	def test_delete_needs_suspend_and_typed_confirmation(self):
		with self.assertRaises(frappe.ValidationError):
			api.delete_site(self.doc.name, self.doc.domain)  # still Active
		self.doc.db_set("status", "Suspended")
		with self.assertRaises(frappe.ValidationError):
			api.delete_site(self.doc.name, "something else")
		with patch("kordalo_control.provision.enqueue_delete") as enqueue:
			api.delete_site(self.doc.name, self.doc.domain.upper())
		enqueue.assert_called_once_with(self.doc.name)
		self.assertEqual(frappe.db.get_value("Client Site", self.doc.name, "status"), "Deleting")

	def test_the_delete_job_backs_up_archives_and_unmaps(self):
		with patch("kordalo_control.domains.socket.getaddrinfo", side_effect=OSError):
			api.add_domain(self.doc.name, "gone-soon.pk")
		self.doc.db_set("status", "Deleting")
		calls = []
		with (
			patch.dict(os.environ, {"DB_ROOT_PASSWORD": ROOT_PASSWORD}),
			patch("kordalo_control.provision.bench.site_exists", return_value=True),
			patch(
				"kordalo_control.provision.bench.run", side_effect=lambda args, **kw: calls.append((args, kw))
			),
		):
			provision.delete_site(self.doc.name)
		doc = frappe.get_doc("Client Site", self.doc.name)
		self.assertEqual(doc.status, "Deleted", doc.provision_log)
		self.assertTrue(doc.deleted_on)
		args, kwargs = calls[0]
		self.assertEqual(args[:2], ["drop-site", "kctest-dom.localhost"])
		self.assertIn(os.path.join(self.sites, provision.ARCHIVE_DIR), args)
		self.assertIn(ROOT_PASSWORD, kwargs["secrets"])
		self.assertNotIn(ROOT_PASSWORD, doc.provision_log)
		self.assertNotIn("gone-soon.pk", self.read_map())

	def test_a_failed_delete_leaves_the_site_suspended(self):
		self.doc.db_set("status", "Deleting")
		with (
			patch.dict(os.environ, {"DB_ROOT_PASSWORD": ROOT_PASSWORD}),
			patch("kordalo_control.provision.bench.site_exists", return_value=True),
			patch("kordalo_control.provision.bench.run", side_effect=provision.bench.BenchError("disk full")),
		):
			provision.delete_site(self.doc.name)
		doc = frappe.get_doc("Client Site", self.doc.name)
		self.assertEqual(doc.status, "Suspended")
		self.assertIn("FAILED: disk full", doc.provision_log)

	def test_a_live_site_record_cannot_be_trashed(self):
		with patch(
			"kordalo_control.kordalo_control.doctype.client_site.client_site.site_exists", return_value=True
		):
			with self.assertRaises(frappe.ValidationError):
				frappe.delete_doc("Client Site", self.doc.name)
