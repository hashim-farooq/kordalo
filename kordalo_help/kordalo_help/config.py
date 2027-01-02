"""Help assistant settings: site config (`frappe.conf`) first, then environment variables."""

import os
from dataclasses import dataclass, field
from typing import Any

import frappe

DEFAULT_PROVIDERS = "anthropic,groq,openrouter"
DEFAULT_DAILY_LIMIT = 50
DEFAULT_CACHE_TTL = 86400

MAX_SECTIONS = 5
MAX_CONTEXT_CHARS = 12000
MAX_QUESTION_CHARS = 1000
HISTORY_MESSAGES = 6
MAX_HISTORY_MESSAGE_CHARS = 2000
REQUEST_TIMEOUT = 30
TEMPERATURE = 0.2
MAX_TOKENS = 800
# Questions people asked (Help Question) are kept this long for the owner's inbox.
QUESTION_RETENTION_DAYS = 180

# Anthropic answers with Claude through its own SDK; the others speak the OpenAI chat format.
ANTHROPIC_MAX_TOKENS = 4000
ANTHROPIC_TIMEOUT = 60
ANTHROPIC_EFFORT = "low"
# The guide library is cached for an hour, so repeat questions read it at a tenth of the price.
ANTHROPIC_CACHE_TTL = "1h"
# Claude can look up the asker's own numbers (kordalo_help.lookups) and open the guides it only has
# the titles of: at most this many rounds per question (then it answers with what it has), all
# within this many seconds, so a question stays under nginx's 120 s.
MAX_LOOKUP_ROUNDS = 5
ANTHROPIC_TOTAL_SECONDS = 100
# After this long, no further provider is tried for a question.
REQUEST_BUDGET_SECONDS = 110
# While Claude writes, the answer shows in the asker's browser (Socket.IO), updated this often.
# A stream that goes quiet for STREAM_GAP_SECONDS has stalled, so a stall near the end of the time
# above still ends before nginx's 120 s.
STREAM_EVERY_SECONDS = 0.25
STREAM_GAP_SECONDS = 15
MAX_STREAM_CHARS = 20000

PROVIDER_DEFAULTS: dict[str, dict[str, Any]] = {
	"anthropic": {
		"kind": "anthropic",
		"base_url": "",
		"model": "claude-opus-5-5",
		"headers": {},
	},
	"groq": {
		"base_url": "https://api.groq.com/openai/v1",
		"model": "llama-3.3-70b-versatile",
		"headers": {},
	},
	"openrouter": {
		"base_url": "https://openrouter.ai/api/v1",
		"model": "meta-llama/llama-3.3-70b-instruct:free",
		"headers": {"X-Title": "Kordalo Help"},
	},
}


@dataclass(frozen=True)
class Provider:
	name: str
	base_url: str
	model: str
	api_key: str = field(repr=False)
	headers: dict[str, str] = field(default_factory=dict)
	kind: str = "openai"

	def __repr__(self) -> str:
		return f"Provider(name={self.name!r}, model={self.model!r})"


def get_setting(key: str, default: Any = None) -> Any:
	"""Return `frappe.conf[key]`, else the `KEY` environment variable, else `default`."""
	value = (frappe.conf or {}).get(key)
	if value is None or value == "":
		value = os.environ.get(key.upper())
	if value is None or (isinstance(value, str) and value.strip() == ""):
		return default
	return value.strip() if isinstance(value, str) else value


def as_bool(value: Any, default: bool = True) -> bool:
	if value is None:
		return default
	if isinstance(value, bool):
		return value
	if isinstance(value, int | float):
		return bool(value)
	return str(value).strip().lower() not in ("0", "false", "no", "off", "")


def as_int(value: Any, default: int) -> int:
	try:
		return int(str(value).strip())
	except (TypeError, ValueError):
		return default


def is_enabled_flag() -> bool:
	return as_bool(get_setting("help_ai_enabled"), True)


def lookups_enabled() -> bool:
	"""Whether Claude may look up the asker's own data (site config help_ai_lookups; on by default)."""
	return as_bool(get_setting("help_ai_lookups"), True)


def daily_limit() -> int:
	return max(1, as_int(get_setting("help_ai_daily_limit"), DEFAULT_DAILY_LIMIT))


def cache_ttl() -> int:
	return max(1, as_int(get_setting("help_ai_cache_ttl"), DEFAULT_CACHE_TTL))


def provider_names() -> list[str]:
	raw = get_setting("help_ai_providers", DEFAULT_PROVIDERS)
	names = raw if isinstance(raw, list | tuple) else str(raw).split(",")
	# Whenever an Anthropic key is set, Claude answers first; the others are fallbacks.
	if get_setting("anthropic_api_key"):
		names = ["anthropic", *names]
	result: list[str] = []
	for name in names:
		name = str(name).strip().lower()
		if name and name not in result:
			result.append(name)
	return result


def configured_providers() -> list[Provider]:
	"""Providers in fallback order that have an API key, base URL and model."""
	providers: list[Provider] = []
	for name in provider_names():
		defaults = PROVIDER_DEFAULTS.get(name)
		if not defaults:
			continue
		api_key = get_setting(f"{name}_api_key")
		model = get_setting(f"{name}_model", defaults["model"])
		if not api_key or not model:
			continue
		providers.append(
			Provider(
				name=name,
				base_url=defaults["base_url"],
				model=str(model),
				api_key=str(api_key),
				headers=dict(defaults["headers"]),
				kind=defaults.get("kind", "openai"),
			)
		)
	return providers
