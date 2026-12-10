import difflib
import math
import re
from collections import Counter

from app.services.lexicon import EXTRA_STOP, expand

STOP = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "is", "are", "was", "were", "be", "can",
    "i", "me", "my", "you", "your", "it", "its", "this", "that", "do", "does", "did", "should", "what", "how",
    "when", "why", "which", "who", "if", "at", "as", "by", "from", "about", "will", "would", "could", "have",
    "has", "had", "am", "so", "not", "no", "yes", "any", "some", "there", "than", "then", "them", "they", "we",
    "ka", "ki", "ke", "ko", "se", "mein", "main", "hai", "hain", "kya", "aur", "par", "ya", "to", "kar", "karna",
    "si", "kaun", "kaise", "kab", "kahan", "kyun", "karein", "karen", "kare", "lein", "len", "le", "dein", "den", "de",
    "ho", "hota", "hoti", "hote", "hoga", "na", "nahi", "nahin", "liye", "wala", "wali", "wale", "ek", "bhi", "agar",
    "kuch", "koi", "mujhe", "mera", "meri", "mere", "tak", "sakta", "sakti", "sakte", "chahiye", "kaun",
    "کا", "کی", "کے", "کو", "سے", "میں", "ہے", "ہیں", "کیا", "اور", "پر", "یا", "کب", "کیسے", "کون", "کیوں", "نہیں", "بھی", "کر", "کرنا", "لیں", "دیں", "ہو", "ہوتا", "ہوتی", "کوئی", "مجھے", "میرا", "میری", "سکتا", "سکتی", "چاہیے", "لیے", "ایک",
}

STOP |= EXTRA_STOP

TOKEN = re.compile(r"[\w']+", re.UNICODE)
_cache = {}


def stem(word):
    word = word.strip("'")
    changed = True
    while changed:
        changed = False
        for suffix in ("ing", "ed", "es", "ic", "s"):
            if len(word) > len(suffix) + 3 and word.endswith(suffix):
                word = word[: -len(suffix)]
                changed = True
                break
    return word


def tokens(text):
    return [stem(word) for word in TOKEN.findall(text.lower()) if word not in STOP and len(word) > 1]


def query_groups(text):
    groups = []
    seen = set()
    for raw in TOKEN.findall(text.lower()):
        if raw in STOP or len(raw) < 2:
            continue
        main = stem(raw)
        if main in seen:
            continue
        seen.add(main)
        group = [main]
        for extra in expand(raw):
            word = stem(extra)
            if word not in group:
                group.append(word)
        groups.append(group)
    return groups


def query_terms(text):
    return [group[0] for group in query_groups(text)]


def clean_display(text):
    lines = [line for line in text.split("\n") if not line.strip().lower().startswith("also searched as:")]
    return "\n".join(lines).strip()


def split_chunks(doc):
    parts = [p.strip() for p in doc["body"].split("\n\n") if p.strip()]
    keywords = tokens(f"{doc.get('body_ur', '')} {doc.get('body_ro', '')}")
    body_parts = []
    for part in parts:
        if part.lower().startswith("also searched as:"):
            keywords.extend(tokens(part))
        else:
            body_parts.append(part)
    chunks = []
    for index, part in enumerate(body_parts):
        words = tokens(f"{doc['title']} {part}") + keywords
        if not words:
            continue
        chunks.append({"doc_id": doc["id"], "index": index, "title": doc["title"], "text": part, "terms": Counter(words)})
    return chunks


def _signature(conn):
    row = conn.execute(
        "SELECT COUNT(*), COALESCE(MAX(updated_at), ''), COALESCE(SUM(enabled), 0), COALESCE(SUM(id), 0) FROM knowledge_docs"
    ).fetchone()
    path = conn.execute("PRAGMA database_list").fetchone()[2]
    return path, tuple(row)


def invalidate():
    _cache.clear()


def build_index(conn):
    docs = conn.execute(
        "SELECT id, title, topic, source, licence, body, body_ur, body_ro FROM knowledge_docs WHERE enabled = 1 ORDER BY id"
    ).fetchall()
    chunks = []
    meta = {}
    for doc in docs:
        meta[doc["id"]] = dict(doc)
        chunks.extend(split_chunks(dict(doc)))
    document_frequency = Counter()
    for chunk in chunks:
        document_frequency.update(chunk["terms"].keys())
    total = sum(sum(chunk["terms"].values()) for chunk in chunks)
    average = total / len(chunks) if chunks else 1
    vocabulary = sorted(term for term in document_frequency if len(term) >= 4 and term.isascii())
    return {"chunks": chunks, "df": document_frequency, "avg": average, "meta": meta, "vocabulary": vocabulary}


def get_index(conn):
    path, signature = _signature(conn)
    cached = _cache.get(path)
    if cached is None or cached["signature"] != signature:
        cached = {"signature": signature, "index": build_index(conn)}
        _cache[path] = cached
    return cached["index"]


def term_score(index, chunk, term, length, k1=1.5, b=0.75):
    frequency = chunk["terms"].get(term, 0)
    if frequency == 0:
        return 0.0
    count = len(index["chunks"])
    df = index["df"].get(term, 0)
    idf = math.log(1 + (count - df + 0.5) / (df + 0.5))
    return idf * (frequency * (k1 + 1)) / (frequency + k1 * (1 - b + b * length / index["avg"]))


def score_chunk(index, chunk, groups):
    length = sum(chunk["terms"].values())
    score = 0.0
    matched = 0
    for group in groups:
        best = max(term_score(index, chunk, term, length) for term in group)
        if best > 0:
            score += best
            matched += 1
    return score, matched


def fix_typos(index, groups):
    fixed = []
    for group in groups:
        if any(term in index["df"] for term in group):
            fixed.append(group)
            continue
        word = group[0]
        if len(word) >= 6 and word.isascii():
            close = difflib.get_close_matches(word, index["vocabulary"], n=2, cutoff=0.84)
            group = group + [match for match in close if match not in group and match[0] == word[0]]
        fixed.append(group)
    return fixed


def search(conn, question, limit=3):
    groups = query_groups(question)
    if not groups:
        return []
    index = get_index(conn)
    groups = fix_typos(index, groups)
    ranked = []
    for chunk in index["chunks"]:
        score, matched = score_chunk(index, chunk, groups)
        if score <= 0:
            continue
        ranked.append((score, matched / len(groups), chunk))
    ranked.sort(key=lambda entry: entry[0], reverse=True)
    if ranked:
        floor = ranked[0][0] * 0.4
        ranked = [entry for entry in ranked if entry[0] >= floor]
    results = []
    used = set()
    for score, coverage, chunk in ranked:
        if chunk["doc_id"] in used:
            continue
        used.add(chunk["doc_id"])
        doc = index["meta"][chunk["doc_id"]]
        results.append(
            {
                "doc_id": chunk["doc_id"],
                "title": doc["title"],
                "topic": doc["topic"],
                "source": doc["source"],
                "licence": doc["licence"],
                "text": clean_display(chunk["text"]),
                "text_ur": doc["body_ur"],
                "text_ro": doc["body_ro"],
                "score": round(score, 3),
                "coverage": round(coverage, 3),
            }
        )
        if len(results) >= limit:
            break
    return results


def confidence_for(results):
    if not results:
        return "none"
    best = results[0]["coverage"]
    if best >= 0.6:
        return "high"
    if best >= 0.4:
        return "medium"
    if best >= 0.3:
        return "low"
    return "none"
