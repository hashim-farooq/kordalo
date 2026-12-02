"""BM25 search over guide sections, with a small tokenizer (stopwords, light plural stemming)."""

import math
import re
from dataclasses import dataclass, field

from kordalo_help.guides import Guide, Section, strip_markdown

K1 = 1.2
B = 0.75
TITLE_WEIGHT = 3
KEYWORD_WEIGHT = 2
HEADING_WEIGHT = 2
CONTENT_WEIGHT = 1

STOPWORDS = frozenset(
	"""a about after all also am an and any are as at be been before but by can could did do does doing for
	from get had has have he her here him his how i if in into is it its just me my need no not of on once or
	our out please she should so some than that the their them then there these they this those to too up us
	very want was we were what when where which while who why will with would you your""".split()
)

_SPLIT = re.compile(r"[\W_]+", re.U)


def tokenize(text: str) -> list[str]:
	tokens: list[str] = []
	for word in _SPLIT.split((text or "").lower()):
		if len(word) < 2 or word in STOPWORDS:
			continue
		tokens.append(stem(word))
	return tokens


def stem(word: str) -> str:
	length = len(word)
	if length > 4 and word.endswith("ies"):
		return word[:-3] + "y"
	if length > 4 and word.endswith(("sses", "shes", "ches", "xes")):
		return word[:-2]
	if length > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
		return word[:-1]
	return word


@dataclass
class SearchIndex:
	docs: list[tuple[str, int]] = field(default_factory=list)
	lengths: list[float] = field(default_factory=list)
	postings: dict[str, dict[int, int]] = field(default_factory=dict)
	average_length: float = 0.0


def _add(frequencies: dict[str, int], tokens: list[str], weight: int) -> None:
	for token in tokens:
		frequencies[token] = frequencies.get(token, 0) + weight


def build_search_index(guides: list[Guide]) -> SearchIndex:
	index = SearchIndex()
	for guide in guides:
		title_tokens = tokenize(guide.title)
		keyword_tokens = tokenize(" ".join(guide.keywords))
		for position, section in enumerate(guide.sections):
			doc_id = len(index.docs)
			index.docs.append((guide.path, position))
			frequencies: dict[str, int] = {}
			_add(frequencies, title_tokens, TITLE_WEIGHT)
			_add(frequencies, keyword_tokens, KEYWORD_WEIGHT)
			if section.heading != guide.title:
				_add(frequencies, tokenize(section.heading), HEADING_WEIGHT)
			if section.is_intro:
				_add(frequencies, tokenize(guide.summary), CONTENT_WEIGHT)
			_add(frequencies, tokenize(section.content), CONTENT_WEIGHT)
			index.lengths.append(float(sum(frequencies.values())))
			for term, frequency in frequencies.items():
				index.postings.setdefault(term, {})[doc_id] = frequency
	if index.lengths:
		index.average_length = sum(index.lengths) / len(index.lengths)
	return index


def search_sections(
	index: SearchIndex, guides: list[Guide], query: str, limit: int = 5
) -> list[tuple[float, Section]]:
	"""Top sections for `query`, restricted to `guides` (the guides the user may see)."""
	if limit < 1:
		return []
	terms = list(dict.fromkeys(tokenize(query)))
	visible = {g.path: g for g in guides}
	document_count = len(index.docs)
	if not terms or not visible or not document_count:
		return []

	average = index.average_length or 1.0
	scores: dict[int, float] = {}
	for term in terms:
		postings = index.postings.get(term)
		if not postings:
			continue
		frequency = len(postings)
		idf = math.log(1 + (document_count - frequency + 0.5) / (frequency + 0.5))
		for doc_id, tf in postings.items():
			if index.docs[doc_id][0] not in visible:
				continue
			norm = 1 - B + B * (index.lengths[doc_id] / average)
			scores[doc_id] = scores.get(doc_id, 0.0) + idf * (tf * (K1 + 1)) / (tf + K1 * norm)

	results: list[tuple[float, Section]] = []
	for doc_id in sorted(scores, key=lambda d: (-scores[d], d)):
		path, position = index.docs[doc_id]
		sections = visible[path].sections
		if position < len(sections):
			results.append((scores[doc_id], sections[position]))
		if len(results) >= limit:
			break
	return results


def snippet(text: str, query: str, length: int = 160) -> str:
	"""Plain-text excerpt of `text`, centred on the first query word found."""
	plain = strip_markdown(text)
	if len(plain) <= length:
		return plain
	lower = plain.lower()
	start = 0
	for word in re.split(r"\s+", (query or "").lower()):
		if len(word) >= 2 and (found := lower.find(word)) >= 0:
			start = max(0, found - length // 3)
			break
	piece = plain[start : start + length].strip()
	return ("… " if start else "") + piece + ("…" if start + length < len(plain) else "")
