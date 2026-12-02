"""``python -m kordalo_control.run_remote <site> <function> <json kwargs>`` (run from the sites folder).

Calls ``kordalo_control.remote.<function>`` on a client site and prints its result as one JSON
line. ``bench execute`` cannot be used because kordalo_control is not installed on client sites.
"""

import json
import sys

import frappe

RESULT_MARKER = "KORDALO_RESULT:"


def main(site: str, function: str, kwargs: str) -> None:
	from kordalo_control import remote

	if function.startswith("_") or not callable(getattr(remote, function, None)):
		raise SystemExit(f"Unknown function: {function}")
	frappe.init(site=site, sites_path=".")
	try:
		frappe.connect()
		frappe.set_user("Administrator")
		result = getattr(remote, function)(**json.loads(kwargs or "{}"))
		frappe.db.commit()
	finally:
		frappe.destroy()
	print(RESULT_MARKER + json.dumps(result, default=str))


if __name__ == "__main__":
	main(*sys.argv[1:4])
