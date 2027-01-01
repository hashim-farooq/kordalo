"""Whitelisted endpoints for the Help page. All of them require a logged-in user."""

import re
from typing import Any

import frappe
from frappe import _

from kordalo_help import assistant, config, suggestions
from kordalo_help.guides import find_visible_guide, get_index, visible_guides
from kordalo_help.render import answer_to_safe_html, render_guide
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
	enabled = assistant.is_enabled()
	return {
		"enabled": enabled,
		# A few questions to start with that fit this person's job.
		"suggestions": [_(question) for question in suggestions.for_user(frappe.session.user)]
		if enabled
		else [],
		"daily_limit": config.daily_limit(),
		"remaining": assistant.remaining_today(),
		# The owner (System Manager) sees what people asked, on the Help page.
		# (Before a deploy has migrated this site the doctype doesn't exist yet.)
		"sees_questions": bool(
			frappe.db.table_exists(assistant.QUESTION_DOCTYPE)
			and frappe.has_permission(assistant.QUESTION_DOCTYPE, "read")
		),
	}


@frappe.whitelist(methods=["POST"])
def ask(
	question: str | None = None,
	history: Any = None,
	screen: str | None = None,
	screen_error: str | None = None,
	stream_id: str | None = None,
) -> dict[str, Any]:
	"""Ask the assistant. Errors come back as `error` ("unavailable" or "rate_limited") with a message.

	`screen` is the page the person is on (e.g. "Sales Invoice form"), sent by the Ask button.
	`screen_error` is the error or warning Kordalo just showed there, when the person includes it.
	`stream_id` (letters, digits, - or _) tags the "kordalo_help_answer" realtime events that show
	the answer in that browser tab while it is written; the full answer is still returned here.
	"""
	_require_login()
	try:
		result = assistant.ask(question, history, screen=screen, error=screen_error, stream_id=stream_id)
		result["answer_html"] = answer_to_safe_html(result["answer"])
		result["error"] = None
	except assistant.AssistantUnavailable as error:
		result = {"error": "unavailable", "message": _(str(error)), "answer": "", "sources": []}
	except assistant.AssistantRateLimited as error:
		result = {"error": "rate_limited", "message": _(str(error)), "answer": "", "sources": []}
	result["remaining"] = assistant.remaining_today()
	result["enabled"] = assistant.is_enabled()
	return result


MAX_NOTE_CHARS = 500


@frappe.whitelist(methods=["POST"])
def feedback(question_id: str | None = None, helpful: Any = None, note: str | None = None) -> dict[str, Any]:
	"""Thumbs up or down on an answer, with an optional note. Only the person who asked can give it."""
	_require_login()
	name = str(question_id or "")
	owner = frappe.db.get_value(assistant.QUESTION_DOCTYPE, name, "owner") if name else None
	if not owner or owner != frappe.session.user:
		# The same answer whether it doesn't exist or isn't theirs: never reveal other people's questions.
		frappe.throw(_("This answer was not found."), frappe.DoesNotExistError)
	is_helpful = str(helpful).strip().lower() in ("1", "true", "yes")
	# Plain text only, like the on-screen message: it is shown in lists and reports and copied to
	# the admin panel, so no markup may survive.
	text = " ".join(re.sub(r"[<>\x00-\x1f\x7f]", " ", str(note or "")).split())[:MAX_NOTE_CHARS]
	frappe.db.set_value(
		assistant.QUESTION_DOCTYPE,
		name,
		{"feedback": "Helpful" if is_helpful else "Not helpful", "feedback_note": "" if is_helpful else text},
		update_modified=False,
	)
	return {"ok": True}
