"""Server-side Markdown rendering for guides and assistant answers (always sanitized)."""

import html
import re

import nh3
from frappe.utils import md_to_html
from frappe.utils.html_utils import sanitize_html

from kordalo_help.guides import Guide, GuideIndex, slugify, unique_anchor

_HEADING = re.compile(r"<h([1-6])(?:\s[^>]*)?>(.*?)</h\1>", re.S)
_LEADING_H1 = re.compile(r"\A\s*#\s+[^\n]*\n")


def markdown_to_safe_html(markdown: str) -> str:
	return sanitize_html(str(md_to_html(markdown or "") or ""), always_sanitize=True)


# An assistant answer can quote names other staff typed (a customer's, from a lookup), so a crafted
# name could ask for a picture or a link carrying numbers to an outside address. Answers need
# neither: no images, and only links within Kordalo ("/app/help/...").
ANSWER_TAGS = {
	"p", "br", "hr", "strong", "b", "em", "i", "code", "pre", "blockquote",
	"ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6", "a",
	"table", "thead", "tbody", "tr", "th", "td",
}  # fmt: skip


# A path within Kordalo: "/" then anything but another "/" or a backslash, with no spaces, tabs, line
# breaks or other control characters anywhere (a browser drops tabs and line breaks from a link, so
# "/<tab>/x.example" would open x.example).
_LOCAL_HREF = re.compile(r"/(?![/\\])[^\x00-\x20\x7f\\]*")


def _only_local_links(element: str, attribute: str, value: str) -> str | None:
	if element == "a" and attribute == "href":
		return value if _LOCAL_HREF.fullmatch(value) else None
	return value


def answer_to_safe_html(markdown: str) -> str:
	"""An assistant answer as HTML: Markdown basics only, no images, links only within Kordalo."""
	return nh3.clean(
		str(md_to_html(markdown or "") or ""),
		tags=ANSWER_TAGS,
		attributes={"a": {"href", "title"}},
		url_schemes=set(),
		attribute_filter=_only_local_links,
	)


def render_guide(guide: Guide, index: GuideIndex | None = None) -> str:
	"""Guide body as sanitized HTML; `##` headings get the same ids as the section anchors."""
	if index is not None and guide.path in index.html:
		return index.html[guide.path]

	body = _LEADING_H1.sub("", guide.body, count=1)
	raw = str(md_to_html(body) or "")
	section_anchors = [s.anchor for s in guide.sections if not s.is_intro]
	used: dict[str, int] = {a: 1 for a in section_anchors}
	h2_position = 0

	def set_id(match: re.Match) -> str:
		nonlocal h2_position
		level, inner = match.group(1), match.group(2)
		text = html.unescape(re.sub(r"<[^>]+>", "", inner))
		if level == "2" and h2_position < len(section_anchors):
			anchor = section_anchors[h2_position]
			h2_position += 1
		else:
			anchor = unique_anchor(slugify(text), used)
		return f'<h{level} id="{html.escape(anchor)}">{inner}</h{level}>'

	rendered = sanitize_html(_HEADING.sub(set_id, raw), always_sanitize=True)
	if index is not None:
		index.html[guide.path] = rendered
	return rendered
