"""Whitelisted endpoints for the Help page. All of them require a logged-in user."""

from typing import Any

import frappe
from frappe import _

from kordalo_help import assistant, config
from kordalo_help.guides import find_visible_guide, get_index, visible_guides
from kordalo_help.render import markdown_to_safe_html, render_guide
from kordalo_help.search import search_sections, snippet

MAX_SEARCH_CHARS = 200
SEARCH_LIMIT = 8


def _require_login() -> None:
	if frappe.session.user == "Guest":
		frappe.throw(_("Please log in to use Help."), frappe.PermissionError)


def _guide_summary(guide) -> dict[str, Any]:
	return {"path": guide.path, "title": guide.title, "summary": guide.summary}


@frappe.whitelist(methods=["GET", "POST"])
def list_guides() -> list[dict[str, Any]]:
	"""Visible guides grouped by area, in reading order."""
	_require_login()
	groups: dict[str, dict[str, Any]] = {}
	for guide in visible_guides():
		group = groups.setdefault(guide.area, {"area": guide.area, "label": guide.area_label, "guides": []})
		group["guides"].append(_guide_summary(guide))
	return list(groups.values())


@frappe.whitelist(methods=["GET", "POST"])
def search(query: str | None = None) -> list[dict[str, Any]]:
	"""Best matching guide sections for `query`."""
	_require_login()
	query = (query or "").strip()[:MAX_SEARCH_CHARS]
	if len(query) < 2:
		return []
	index = get_index()
	results = []
	for score, section in search_sections(index.search, visible_guides(index=index), query, SEARCH_LIMIT):
		guide = index.by_path[section.guide_path]
		results.append(
			{
				"path": guide.path,
				"title": guide.title,
				"area": guide.area_label,
				"heading": "" if section.is_intro else section.heading,
				"anchor": "" if section.is_intro else section.anchor,
				"snippet": snippet(section.content, query),
				"score": round(score, 4),
			}
		)
	return results


@frappe.whitelist(methods=["GET", "POST"])
def get_guide(path: str | None = None) -> dict[str, Any]:
	"""One guide rendered as sanitized HTML. `path` must be a guide in the index that the user may see."""
	_require_login()
	guide = find_visible_guide(path)
	if not guide:
		frappe.throw(_("This guide was not found."), frappe.DoesNotExistError)
	return {
		"path": guide.path,
		"title": guide.title,
		"summary": guide.summary,
		"area": guide.area,
		"area_label": guide.area_label,
		"where": guide.where,
		"html": render_guide(guide, get_index()),
		"sections": [{"heading": s.heading, "anchor": s.anchor} for s in guide.sections if not s.is_intro],
	}


@frappe.whitelist(methods=["GET", "POST"])
def status() -> dict[str, Any]:
	"""Whether the assistant is available, and how many questions the user has left today."""
	_require_login()
	return {
		"enabled": assistant.is_enabled(),
		"daily_limit": config.daily_limit(),
		"remaining": assistant.remaining_today(),
	}


@frappe.whitelist(methods=["POST"])
def ask(
	question: str | None = None,
	history: Any = None,
	screen: str | None = None,
	screen_error: str | None = None,
) -> dict[str, Any]:
	"""Ask the assistant. Errors come back as `error` ("unavailable" or "rate_limited") with a message.

	`screen` is the page the person is on (e.g. "Sales Invoice form"), sent by the Ask button.
	`screen_error` is the error or warning Kordalo just showed there, when the person includes it.
	"""
	_require_login()
	try:
		result = assistant.ask(question, history, screen=screen, error=screen_error)
		result["answer_html"] = markdown_to_safe_html(result["answer"])
		result["error"] = None
	except assistant.AssistantUnavailable as error:
		result = {"error": "unavailable", "message": _(str(error)), "answer": "", "sources": []}
	except assistant.AssistantRateLimited as error:
		result = {"error": "rate_limited", "message": _(str(error)), "answer": "", "sources": []}
	result["remaining"] = assistant.remaining_today()
	result["enabled"] = assistant.is_enabled()
	return result
