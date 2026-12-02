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

# Roman Urdu (and a few common misspellings) as users type them, mapped to the words the guides use.
URDU_STOPWORDS = frozenset(
	"""aur ka ke ki ko se mein main me pe par hai hain tha thi the ho hoga hogi hua hui hue gaya gya gayi
	kaise kese kesay kaisay kahan kidhar kya kyun kab jab tab yeh ye woh wo is us un isko usko unko mujhe
	mera meri mere apna apni apne karna karni karne karun karoon karu kar kare karo krna kro hota hoti
	sakta sakti sakte chahiye chahta chahte raha rahi rahe wala wali wale walay sirf bas bhi nahi nahin
	na ab abhi dobara phir koi kuch sab sara sari dekhna dekhun dekhu dekhein pata chalega chalta
	likhun likhni likhna dalun dalna daalna dena hona""".split()
)

SYNONYMS: dict[str, str] = {
	"udhaar": "credit outstanding unpaid",
	"udhar": "credit outstanding unpaid",
	"udhaari": "credit outstanding",
	"khata": "ledger balance",
	"khaata": "ledger balance",
	"khaate": "ledger balance",
	"khate": "ledger balance",
	"hisaab": "ledger balance account",
	"hisab": "ledger balance account",
	"baqi": "balance outstanding",
	"baaqi": "balance outstanding",
	"baqaya": "opening balance outstanding",
	"bakaya": "opening balance outstanding",
	"purane": "opening old",
	"purana": "opening old",
	"maal": "stock goods item",
	"bikri": "sale sell",
	"becha": "sale sell",
	"bechna": "sale sell",
	"farokht": "sale sell",
	"khareed": "purchase buy",
	"khareeda": "purchase buy",
	"kharida": "purchase buy",
	"liye": "purchase bought",
	"kharcha": "expense",
	"kharche": "expense",
	"kiraya": "rent expense",
	"bijli": "electricity expense",
	"tankhwah": "salary wage",
	"tankha": "salary wage",
	"dihari": "daily wage",
	"dihaari": "daily wage",
	"mazdoori": "daily wage",
	"mazdoor": "worker staff wage",
	"peshgi": "advance",
	"nafa": "profit",
	"munafa": "profit",
	"nuqsan": "loss",
	"nuksan": "loss",
	"galla": "till cash drawer",
	"gallah": "till cash drawer",
	"raseed": "receipt print",
	"parchi": "receipt print invoice",
	"bill": "invoice",
	"wapas": "return",
	"wapsi": "return",
	"paise": "payment money",
	"paisay": "payment money",
	"raqam": "amount payment",
	"diye": "paid payment received",
	"diya": "paid payment",
	"lene": "receivable owe",
	"dene": "payable owe",
	"tol": "weight kg",
	"wazan": "weight kg",
	"kilo": "kg",
	"daam": "price rate",
	"qeemat": "price rate",
	"rate": "rate price",
	"naya": "new add",
	"nayi": "new add",
	"naye": "new add",
	"banda": "user person",
	"ladka": "user staff",
	"ladke": "user staff",
	"login": "login user password",
	"aaj": "today",
	"kal": "yesterday date",
	"galat": "wrong cancel correct",
	"theek": "correct fix",
	"alag": "separate",
	"dukaan": "shop company",
	"karobar": "company business",
	"company": "company",
	"reciept": "receipt",
	"recipt": "receipt",
	"purchse": "purchase",
	"purchace": "purchase",
	"stok": "stock",
	"custmer": "customer",
	"cust": "customer",
	"suplier": "supplier",
	"supplyer": "supplier",
	"pasword": "password",
	"invoce": "invoice",
	"drawer": "drawer till cash",
	"split": "payment mode split",
	"partial": "part payment",
}


def tokenize(text: str) -> list[str]:
	tokens: list[str] = []
	for word in _SPLIT.split((text or "").lower()):
		if len(word) < 2 or word in STOPWORDS or word in URDU_STOPWORDS:
			continue
		for part in SYNONYMS.get(word, word).split():
			if part not in STOPWORDS:
				tokens.append(stem(part))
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
