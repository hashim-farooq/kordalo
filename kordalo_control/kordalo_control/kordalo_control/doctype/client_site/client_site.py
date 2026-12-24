import re

import frappe
from frappe import _
from frappe.model.document import Document

from kordalo_control.bench import site_exists

SUBDOMAIN = re.compile(r"^[a-z0-9]([a-z0-9-]{0,40}[a-z0-9])?$")
RESERVED = {"app", "www", "api", "mail", "admin", "smtp", "ftp", "ns1", "ns2", "static", "assets", "files"}
MIN_PASSWORD = 8


def base_domain() -> str:
	"""Client sites live under this domain: the admin site's own domain without its first label."""
	if configured := frappe.conf.get("client_base_domain"):
		return configured
	site = frappe.local.site or ""
	return site.split(".", 1)[1] if "." in site else "localhost"


class ClientSite(Document):
	def before_naming(self):
		self.subdomain = (self.subdomain or "").strip().lower()
		if not self.domain:
			self.domain = f"{self.subdomain}.{base_domain()}"

	def validate(self):
		if self.is_new() and not self.flags.existing_site:
			self.validate_new_site()

	def validate_new_site(self):
		if not SUBDOMAIN.match(self.subdomain or ""):
			frappe.throw(_("Use only lowercase letters, digits and hyphens for the web address."))
		if self.subdomain in RESERVED:
			frappe.throw(_("{0} is reserved. Choose another web address.").format(self.subdomain))
		if site_exists(self.domain):
			frappe.throw(_("A site called {0} already exists on this server.").format(self.domain))
		for field in ("owner_full_name", "owner_email", "owner_password"):
			if not self.get(field):
				frappe.throw(_("{0} is required.").format(self.meta.get_label(field)))
		frappe.utils.validate_email_address(self.owner_email, throw=True)
		if len(self.owner_password) < MIN_PASSWORD:
			frappe.throw(_("The password must be at least {0} characters.").format(MIN_PASSWORD))
		self.owner_email = self.owner_email.strip().lower()
		self.status = "Queued"

	def after_insert(self):
		if not self.flags.existing_site:
			from kordalo_control.provision import enqueue_provision

			enqueue_provision(self.name)

	def on_trash(self):
		if self.status not in ("Deleted", "Failed") and site_exists(self.domain):
			frappe.throw(_("Delete the site from its Site menu first; this record keeps its history."))
		# Its Help Gaps link to it; Frappe runs on_trash before refusing to delete linked records.
		frappe.db.delete("Help Gap", {"client_site": self.name})
