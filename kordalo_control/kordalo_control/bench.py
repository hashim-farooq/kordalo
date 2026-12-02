"""Run Frappe CLI commands against other sites on this bench.

Commands run in a child process (``python -m frappe.utils.bench_helper frappe ...``, which is what
``bench`` itself runs, or ``python -m kordalo_control.run_remote``) so each one connects to its own
site. Secrets are passed through environment variables where possible and are always removed
from any output that gets logged.
"""

import json
import os
import re
import subprocess
import sys

import frappe

SITE_NAME = re.compile(r"^[a-z0-9]([a-z0-9_-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*$")


class BenchError(Exception):
	pass


def sites_path() -> str:
	return os.path.abspath(frappe.local.sites_path or ".")


def site_exists(site: str | None) -> bool:
	if not site or not SITE_NAME.match(site):
		return False
	return os.path.isfile(os.path.join(sites_path(), site, "site_config.json"))


def hosted_sites() -> list[str]:
	return sorted(s for s in frappe.utils.get_sites(sites_path()) if site_exists(s))


def redact(text: str, secrets=()) -> str:
	for secret in secrets:
		if secret:
			text = text.replace(secret, "*****")
	return text


def run(args: list[str], env: dict | None = None, secrets=(), timeout: int = 1800) -> str:
	"""Run a Frappe CLI command, e.g. ``run(["--site", site, "enable-scheduler"])``."""
	return _python(["-m", "frappe.utils.bench_helper", "frappe", *args], env, secrets, timeout)


def _python(args: list[str], env: dict | None = None, secrets=(), timeout: int = 1800) -> str:
	command = [sys.executable, *args]
	result = subprocess.run(
		command,
		cwd=sites_path(),
		env={**os.environ, **(env or {})},
		capture_output=True,
		text=True,
		timeout=timeout,
	)
	output = redact((result.stdout or "") + (result.stderr or ""), secrets).strip()
	if result.returncode:
		raise BenchError(output[-6000:] or f"exit code {result.returncode}")
	return output


def execute(site: str, function: str, kwargs: dict | None = None, env: dict | None = None, secrets=()):
	"""Call ``kordalo_control.remote.<function>`` on ``site`` and return its (JSON) result."""
	from kordalo_control.run_remote import RESULT_MARKER

	if not site_exists(site):
		raise BenchError(f"There is no site called {site} on this server.")
	output = _python(
		["-m", "kordalo_control.run_remote", site, function, json.dumps(kwargs or {})],
		env=env,
		secrets=secrets,
		timeout=900,
	)
	for line in reversed(output.splitlines()):
		if line.startswith(RESULT_MARKER):
			return json.loads(line[len(RESULT_MARKER) :])
	return None
