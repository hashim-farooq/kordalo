def after_install():
	from kordalo_control.api import import_existing_sites

	import_existing_sites()


def boot_session(bootinfo):
	from kordalo_control.kordalo_control.doctype.client_site.client_site import base_domain

	bootinfo.kordalo_client_base_domain = base_domain()


def complete_admin_setup(country: str = "Pakistan", currency: str = "PKR", timezone: str = "Asia/Karachi"):
	"""Finish the (Frappe-only) setup wizard of the admin site so it opens straight to the panel."""
	import frappe
	from frappe.desk.page.setup_wizard.setup_wizard import setup_complete

	if frappe.is_setup_complete():
		return "already complete"
	setup_complete({"language": "English", "country": country, "timezone": timezone, "currency": currency})
	frappe.db.set_default("desktop:home_page", "client-site")
	frappe.db.commit()
	return "ok"
