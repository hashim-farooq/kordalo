"""Custom domains: a client's own web address (e.g. buttdryfruits.pk) for its Kordalo site.

The web server picks the site from the address it is called on. The admin panel keeps
`sites/domains.map` ("buttdryfruits.pk buttdryfruits.kordalo.com;" per line), which the frontend
container reloads within seconds (docker/frontend.sh). HTTPS comes from Caddy's on-demand TLS, whose
"ask" endpoint (`kordalo_control.api.tls_allowed`) accepts these domains too.
"""

import os
import re
import socket

import frappe
from frappe import _
from frappe.utils import now_datetime

from kordalo_control import bench
from kordalo_control.kordalo_control.doctype.client_site.client_site import base_domain

MAP_FILE = "domains.map"
DOMAIN = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
GONE = ("Deleting", "Deleted")


def normalize(domain: str | None) -> str:
	""" "https://www.Shop.pk/login" -> "www.shop.pk"."""
	text = (domain or "").strip().lower()
	text = re.sub(r"^[a-z]+://", "", text).split("/", 1)[0].split(":", 1)[0]
	return text.rstrip(".")


def validate(domain: str, site_name: str) -> str:
	domain = normalize(domain)
	if not DOMAIN.match(domain):
		frappe.throw(
			_("{0} is not a valid web address. Use something like buttdryfruits.pk.").format(domain or "-")
		)
	base = base_domain()
	if domain == base or domain.endswith("." + base):
		frappe.throw(
			_("Use a domain the client owns. Addresses under {0} are given automatically.").format(base)
		)
	if bench.site_exists(domain):
		frappe.throw(_("{0} is already a site on this server.").format(domain))
	taken = frappe.db.get_value(
		"Client Site Domain",
		{"domain": domain, "parenttype": "Client Site", "parent": ["!=", site_name]},
		"parent",
	)
	if taken:
		frappe.throw(_("{0} is already used by {1}.").format(domain, taken))
	return domain


def server_ip() -> str | None:
	"""The server's public address, set by the deploy scripts (`server_ip` in the admin site config)."""
	return frappe.conf.get("server_ip")


def points_here(domain: str) -> bool | None:
	"""Whether the domain's DNS already points at this server (None when the server address is unknown)."""
	ip = server_ip()
	if not ip:
		return None
	try:
		addresses = {info[4][0] for info in socket.getaddrinfo(domain, 443, socket.AF_INET)}
	except OSError:
		return False
	return ip in addresses


def dns_status(domain: str) -> str:
	return "Points here" if points_here(domain) else "Waiting for DNS"


def mapped_domains() -> dict[str, str]:
	"""Custom domain -> site, for every client site that still exists."""
	rows = frappe.get_all(
		"Client Site Domain", filters={"parenttype": "Client Site"}, fields=["domain", "parent"]
	)
	gone = set(frappe.get_all("Client Site", filters={"status": ["in", GONE]}, pluck="name"))
	return {row.domain: row.parent for row in rows if row.parent not in gone}


def is_mapped(domain: str) -> bool:
	return normalize(domain) in mapped_domains()


def write_map() -> str:
	"""Rewrite sites/domains.map from the Client Site records (atomic; only well-formed lines)."""
	lines = ["# Written by the Kordalo admin panel. Custom domain -> site. Do not edit by hand."]
	for domain, site in sorted(mapped_domains().items()):
		if DOMAIN.match(domain) and bench.SITE_NAME.match(site):
			lines.append(f"{domain} {site};")
	path = os.path.join(bench.sites_path(), MAP_FILE)
	temporary = path + ".tmp"
	with open(temporary, "w", encoding="utf-8") as handle:
		handle.write("\n".join(lines) + "\n")
	os.replace(temporary, path)
	return path


def refresh(doc) -> None:
	for row in doc.custom_domains:
		row.dns_status = dns_status(row.domain)
		row.checked_on = now_datetime()
