"""Loads the Markdown guides (see guides/FORMAT.md), parses them into sections and filters them per user.

Guides live at `guides/<area>/<NN>-<slug>.md`. A guide's public path is `<area>/<slug>` (the `NN-` order
prefix is dropped). The parsed index is cached per worker process and rebuilt whenever a guide file is
added, removed or changed (the cache key hashes the file paths, sizes and modification times).
"""

import hashlib
import os
import re
from dataclasses import dataclass, field
from typing import Any

import frappe
import yaml

SYSTEM_MANAGER = "System Manager"

AREA_ORDER = [
	"getting-started",
	"trader-desk",
	"selling",
	"point-of-sale",
	"buying",
	"stock",
	"accounting",
	"production",
	"crm-projects-support",
	"settings-and-data",
	"companies-and-users",
]

AREA_LABELS = {
	"getting-started": "Getting Started",
	"trader-desk": "Trader Desk",
	"selling": "Selling",
	"point-of-sale": "Point of Sale",
	"buying": "Buying",
	"stock": "Stock",
	"accounting": "Accounting",
	"production": "Production",
	"crm-projects-support": "CRM, Projects and Support",
	"settings-and-data": "Settings and Data",
	"companies-and-users": "Companies and Users",
}

SKIPPED_FILES = {"format.md", "readme.md"}

_FRONT_MATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)(.*)\Z", re.S)
_ORDER_PREFIX = re.compile(r"^(\d+)[-_]")
_FENCE = re.compile(r"^\s*(```|~~~)")
_H1 = re.compile(r"^#\s+(.+?)\s*#*\s*$")
_H2 = re.compile(r"^##\s+(.+?)\s*#*\s*$")
_WHERE = re.compile(r"^\s*\*\*Where:?\*\*:?\s*(.+?)\s*$", re.M)
_SAFE_SEGMENT = re.compile(r"^[a-z0-9][a-z0-9_-]*$")

_index_cache: dict[str, Any] = {"key": None, "index": None}


@dataclass
class Section:
	guide_path: str
	guide_title: str
	heading: str
	anchor: str
	content: str
	is_intro: bool = False


@dataclass
class Guide:
	path: str
	area: str
	slug: str
	file: str
	order: int
	title: str
	summary: str
	app: str
	roles_any: list[str]
	keywords: list[str]
	where: str
	body: str
	# Less common topics (front matter `on_request: true`): the assistant gets only the title and
	# summary with every question and opens the guide when it needs it, so more guides don't make
	# every question cost more.
	on_request: bool = False
	sections: list[Section] = field(default_factory=list)

	@property
	def area_label(self) -> str:
		return area_label(self.area)


@dataclass
class GuideIndex:
	version: str
	guides: list[Guide]
	by_path: dict[str, Guide]
	aliases: dict[str, str]
	search: Any = None
	html: dict[str, str] = field(default_factory=dict)


def get_guides_path() -> str:
	return os.path.join(os.path.dirname(os.path.abspath(__file__)), "guides")


def area_label(area: str) -> str:
	if area in AREA_LABELS:
		return AREA_LABELS[area]
	small = {"and", "of", "or", "the", "to", "in", "for"}
	words = area.replace("_", "-").split("-")
	return " ".join(w if (i and w in small) else w.capitalize() for i, w in enumerate(words) if w)


def area_sort_key(area: str) -> tuple[int, str]:
	return (AREA_ORDER.index(area), "") if area in AREA_ORDER else (len(AREA_ORDER), area)


# ---------------------------------------------------------------- parsing


def parse_front_matter(contents: str) -> tuple[dict[str, Any], str]:
	"""Split a Markdown document into (front matter dict, body)."""
	contents = contents.replace("\r\n", "\n").replace("\r", "\n").lstrip("﻿")
	match = _FRONT_MATTER.match(contents)
	if not match:
		return {}, contents
	return parse_yaml(match.group(1)), match.group(2).lstrip("\n")


def parse_yaml(text: str) -> dict[str, Any]:
	"""YAML first; loose YAML written by guide authors (e.g. "summary: a: b") falls back to a line parser."""
	try:
		parsed = yaml.safe_load(text)
	except yaml.YAMLError:
		return parse_simple_yaml(text)
	return parsed if isinstance(parsed, dict) else parse_simple_yaml(text)


def parse_simple_yaml(text: str) -> dict[str, Any]:
	"""Parse `key: value`, `key: [a, b]` and `key:` followed by `  - item` lines."""
	result: dict[str, Any] = {}
	list_key: str | None = None
	for line in text.split("\n"):
		if not line.strip() or line.lstrip().startswith("#"):
			continue
		item = re.match(r"^\s+-\s*(.*)$", line)
		if list_key is not None and item:
			result[list_key].append(_unquote(_strip_comment(item.group(1))))
			continue
		match = re.match(r"^([A-Za-z0-9_\-]+)\s*:\s*(.*)$", line)
		if not match:
			continue
		key, value = match.group(1), _strip_comment(match.group(2))
		list_key = None
		if value == "":
			result[key] = []
			list_key = key
		elif value.startswith("[") and value.endswith("]"):
			result[key] = [_unquote(v.strip()) for v in value[1:-1].split(",") if v.strip()]
		else:
			result[key] = _unquote(value)
	return result


def _strip_comment(value: str) -> str:
	value = value.strip()
	if value[:1] in ("'", '"'):
		return value
	return re.sub(r"\s+#.*$", "", value).strip()


def _unquote(value: str) -> str:
	value = value.strip()
	if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
		return value[1:-1]
	return value


def _string(value: Any) -> str:
	if value is None or isinstance(value, dict | list | tuple):
		return ""
	return str(value).strip()


def _string_list(value: Any) -> list[str]:
	if value is None:
		return []
	if isinstance(value, str):
		value = value.split(",")
	if not isinstance(value, list | tuple):
		value = [value]
	return [s for s in (_string(v) for v in value) if s]


def slugify(text: str) -> str:
	text = clean_heading(text).lower()
	text = re.sub(r"[^\w\s-]", "", text)
	return re.sub(r"[\s_-]+", "-", text).strip("-")


def clean_heading(text: str) -> str:
	text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
	text = text.replace("**", "").replace("__", "").replace("`", "").replace("*", "")
	return re.sub(r"\s+", " ", text).strip()


def strip_markdown(text: str) -> str:
	"""Plain text for snippets: drops emphasis, links, list and heading markers."""
	text = re.sub(r"```.*?```", " ", text, flags=re.S)
	text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
	text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
	text = re.sub(r"^\s{0,3}(#{1,6}|[-*+]|\d+[.)]|>)\s+", "", text, flags=re.M)
	text = re.sub(r"[*_`|]+", "", text)
	return re.sub(r"\s+", " ", text).strip()


def parse_guide(rel_path: str, contents: str) -> Guide:
	"""Parse one guide file. `rel_path` is relative to the guides folder, e.g. `selling/01-quotation.md`."""
	area, filename = rel_path.split("/", 1)
	stem = filename[:-3] if filename.lower().endswith(".md") else filename
	order_match = _ORDER_PREFIX.match(stem)
	order = int(order_match.group(1)) if order_match else 999
	slug = stem[order_match.end() :] if order_match else stem
	path = f"{area}/{slug}".lower()

	meta, body = parse_front_matter(contents)
	title = _string(meta.get("title"))
	if not title:
		h1 = next((_H1.match(line) for line in body.split("\n") if _H1.match(line)), None)
		title = clean_heading(h1.group(1)) if h1 else slug.replace("-", " ").capitalize()

	where_match = _WHERE.search(body)
	body = body.rstrip() + "\n"
	guide = Guide(
		path=path,
		area=area,
		slug=slug,
		file=rel_path,
		order=order,
		title=title,
		summary=_string(meta.get("summary")),
		app=_string(meta.get("app")),
		roles_any=_string_list(meta.get("roles_any")),
		keywords=_string_list(meta.get("keywords")),
		where=strip_markdown(where_match.group(1)) if where_match else "",
		body=body,
		on_request=_string(meta.get("on_request")).lower() in ("true", "yes", "1"),
	)
	guide.sections = split_sections(guide)
	return guide


def split_sections(guide: Guide) -> list[Section]:
	"""Split the body on `## ` headings (outside code fences). Text before the first one is the intro."""
	sections: list[Section] = []
	used: dict[str, int] = {}
	heading, anchor, is_intro = guide.title, slugify(guide.title) or "intro", True
	buffer: list[str] = []
	in_fence = False
	seen_h1 = False

	def flush() -> None:
		content = "\n".join(buffer).strip()
		if content:
			sections.append(Section(guide.path, guide.title, heading, anchor, content, is_intro))
		buffer.clear()

	for line in guide.body.split("\n"):
		if _FENCE.match(line):
			in_fence = not in_fence
			buffer.append(line)
			continue
		if not in_fence and not seen_h1 and is_intro and not "\n".join(buffer).strip() and _H1.match(line):
			seen_h1 = True
			continue
		h2 = None if in_fence else _H2.match(line)
		if h2:
			flush()
			heading = clean_heading(h2.group(1))
			anchor = unique_anchor(slugify(h2.group(1)), used)
			is_intro = False
			continue
		buffer.append(line)
	flush()
	return sections


def unique_anchor(anchor: str, used: dict[str, int]) -> str:
	anchor = anchor or "section"
	used[anchor] = used.get(anchor, 0) + 1
	return anchor if used[anchor] == 1 else f"{anchor}-{used[anchor]}"


# ---------------------------------------------------------------- index


def _guide_files(root: str) -> list[tuple[str, str]]:
	"""(relative path with forward slashes, absolute path) of every `<area>/<file>.md`, sorted."""
	if not os.path.isdir(root):
		return []
	files: list[tuple[str, str]] = []
	for area in sorted(os.listdir(root)):
		area_dir = os.path.join(root, area)
		if area.startswith((".", "_")) or not os.path.isdir(area_dir):
			continue
		for name in sorted(os.listdir(area_dir)):
			full = os.path.join(area_dir, name)
			if not name.lower().endswith(".md") or name.lower() in SKIPPED_FILES or name.startswith("."):
				continue
			if os.path.isfile(full):
				files.append((f"{area}/{name}", full))
	return files


def _version(root: str, files: list[tuple[str, str]]) -> str:
	parts = [root]
	for rel, full in files:
		try:
			stat = os.stat(full)
		except OSError:
			continue
		parts.append(f"{rel}|{stat.st_mtime_ns}|{stat.st_size}")
	return hashlib.md5("\n".join(parts).encode()).hexdigest()


def get_index() -> GuideIndex:
	"""The parsed guides and search index, rebuilt only when the guide files change."""
	from kordalo_help.search import build_search_index

	root = get_guides_path()
	files = _guide_files(root)
	version = _version(root, files)
	cached = _index_cache.get("index")
	if cached is not None and _index_cache.get("key") == version:
		return cached

	guides: list[Guide] = []
	for rel, full in files:
		try:
			with open(full, encoding="utf-8") as handle:
				contents = handle.read()
		except (OSError, UnicodeDecodeError):
			continue
		guides.append(parse_guide(rel, contents))

	guides.sort(key=lambda g: (area_sort_key(g.area), g.order, g.slug))
	by_path: dict[str, Guide] = {}
	aliases: dict[str, str] = {}
	for guide in guides:
		if guide.path in by_path:
			continue
		by_path[guide.path] = guide
		aliases[guide.file[:-3].lower()] = guide.path
		aliases[guide.file.lower()] = guide.path

	index = GuideIndex(version=version, guides=list(by_path.values()), by_path=by_path, aliases=aliases)
	index.search = build_search_index(index.guides)
	_index_cache.update(key=version, index=index)
	return index


def clear_cache() -> None:
	_index_cache.update(key=None, index=None)


def normalize_path(path: str | None) -> str | None:
	"""Validate a user-supplied guide path; returns None for anything that is not `<area>/<slug>`."""
	if not isinstance(path, str):
		return None
	path = path.strip().replace("\\", "/").strip("/").lower()
	if path.endswith(".md"):
		path = path[:-3]
	parts = path.split("/")
	if len(parts) != 2 or not all(_SAFE_SEGMENT.match(p) for p in parts):
		return None
	return path


def find_guide(path: str | None, index: GuideIndex | None = None) -> Guide | None:
	"""Look a guide up by its public path (or its file path); never touches the filesystem."""
	normalized = normalize_path(path)
	if not normalized:
		return None
	index = index or get_index()
	if normalized in index.by_path:
		return index.by_path[normalized]
	alias = index.aliases.get(normalized)
	return index.by_path.get(alias) if alias else None


# ---------------------------------------------------------------- visibility


def user_roles(user: str | None = None) -> set[str]:
	return set(frappe.get_roles(user or frappe.session.user))


def installed_apps() -> set[str]:
	return set(frappe.get_installed_apps())


def is_visible(guide: Guide, apps: set[str], roles: set[str]) -> bool:
	if guide.app and guide.app not in apps:
		return False
	if SYSTEM_MANAGER in roles or not guide.roles_any:
		return True
	return bool(roles.intersection(guide.roles_any))


def visible_guides(user: str | None = None, index: GuideIndex | None = None) -> list[Guide]:
	index = index or get_index()
	apps, roles = installed_apps(), user_roles(user)
	return [g for g in index.guides if is_visible(g, apps, roles)]


def find_visible_guide(path: str | None, user: str | None = None) -> Guide | None:
	index = get_index()
	guide = find_guide(path, index)
	if guide and is_visible(guide, installed_apps(), user_roles(user)):
		return guide
	return None
