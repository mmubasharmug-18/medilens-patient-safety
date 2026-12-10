import json
import re

from app import config
from app.services import llm, retrieval
from app.services.lexicon import ROMAN_WORDS
from app.services.auth import log_action
from app.services.overview import load_medicines, load_patient
from app.services.security import stamp

EMERGENCY_NUMBERS = [
    {"name": "Rescue", "number": "1122"},
    {"name": "Edhi", "number": "115"},
]

DISCLAIMER = (
    "This is general information, not a diagnosis. It does not replace a doctor or pharmacist."
)

URDU_SCRIPT = re.compile(r"[\u0600-\u06FF]")

TEXT = {
    "en": {
        "disclaimer": DISCLAIMER,
        "banner": "This may be an emergency. Call 1122 now or go to the nearest emergency room.",
        "call": "Call 1122 now or go to the nearest emergency room.",
        "no_match": "I do not have a reliable answer to this in my local knowledge base. Please ask your doctor or pharmacist.",
        "dose": "I cannot tell you how much of a medicine to take. The right amount depends on your age, weight, kidneys and other medicines. Please ask your doctor or pharmacist, or read the dose on your prescription label.",
        "diagnosis": "I cannot diagnose an illness. If you have symptoms that worry you, please see a doctor. If they are severe or sudden, call 1122.",
        "stop or change": "I cannot tell you to stop or change a prescribed medicine. Stopping some medicines suddenly can be dangerous. Please talk to your doctor or pharmacist first.",
    },
    "ur": {
        "disclaimer": "یہ عمومی معلومات ہیں، تشخیص نہیں۔ یہ ڈاکٹر یا فارماسسٹ کا متبادل نہیں ہیں۔",
        "banner": "یہ ہنگامی صورتحال ہو سکتی ہے۔ ابھی 1122 پر کال کریں یا قریبی ایمرجنسی روم جائیں۔",
        "call": "ابھی 1122 پر کال کریں یا قریبی ایمرجنسی روم جائیں۔",
        "no_match": "میرے مقامی علمی ذخیرے میں اس سوال کا قابل بھروسا جواب نہیں ہے۔ براہ کرم اپنے ڈاکٹر یا فارماسسٹ سے پوچھیں۔",
        "dose": "میں یہ نہیں بتا سکتا کہ دوا کتنی لینی ہے۔ صحیح مقدار آپ کی عمر، وزن، گردوں اور دوسری دواؤں پر منحصر ہے۔ براہ کرم ڈاکٹر یا فارماسسٹ سے پوچھیں، یا نسخے کے لیبل پر لکھی خوراک دیکھیں۔",
        "diagnosis": "میں بیماری کی تشخیص نہیں کر سکتا۔ اگر آپ کو پریشان کن علامات ہیں تو ڈاکٹر کو دکھائیں۔ اگر وہ شدید یا اچانک ہوں تو 1122 پر کال کریں۔",
        "stop or change": "میں یہ نہیں کہہ سکتا کہ ڈاکٹر کی لکھی دوا بند یا تبدیل کریں۔ کچھ دوائیں اچانک بند کرنا خطرناک ہو سکتا ہے۔ پہلے اپنے ڈاکٹر یا فارماسسٹ سے بات کریں۔",
    },
    "ro": {
        "disclaimer": "Ye aam maloomat hain, tashkhees nahi. Ye doctor ya pharmacist ka mutabadil nahi hain.",
        "banner": "Ye hangami surat-e-haal ho sakti hai. Abhi 1122 par call karein ya qareebi emergency room jayein.",
        "call": "Abhi 1122 par call karein ya qareebi emergency room jayein.",
        "no_match": "Mere maqami ilmi zakhire mein is sawal ka qabil-e-bharosa jawab nahi hai. Meharbani karke apne doctor ya pharmacist se poochein.",
        "dose": "Main ye nahi bata sakta ke dawa kitni leni hai. Sahi miqdar aap ki umar, wazan, gurdon aur doosri dawaon par munhasir hai. Meharbani karke doctor ya pharmacist se poochein, ya nuskhe ke label par likhi khurak dekhein.",
        "diagnosis": "Main bimari ki tashkhees nahi kar sakta. Agar aap ko pareshan kun alamaat hain to doctor ko dikhayein. Agar wo shadeed ya achanak hon to 1122 par call karein.",
        "stop or change": "Main ye nahi keh sakta ke doctor ki likhi dawa band ya tabdeel karein. Kuch dawaiyan achanak band karna khatarnak ho sakta hai. Pehle apne doctor ya pharmacist se baat karein.",
    },
}

EMERGENCY_PATTERNS = [
    ("chest pain", r"chest pain|pain in (my |the )?chest|heart attack|tight(ness)? in (my |the )?chest|seene? (mein|me|ma) dard|seena dard|dil ka dora|سینے (میں )?درد"),
    ("trouble breathing", r"can'?t breathe|cannot breathe|trouble breathing|difficulty breathing|short(ness)? of breath|gasping|s(a)?a?ns\s*(nahi|nahin|nahe|lene|lena|phool|ukhar|ruk|band|aa nahi|ni )|s(a)?a?ns.{0,25}(mushkil|mushkal|takleef|dikkat|dushwari)|(mushkil|takleef|dikkat).{0,20}s(a)?a?ns|dam ghut|سانس"),
    ("choking", r"\bchoking\b|\bchoked\b|gala band|گلا بند"),
    ("stroke signs", r"\bstroke\b|face (is )?drooping|slurred speech|one side (of (my|the) body )?(is )?(weak|numb)|falij|لقوہ|فالج"),
    ("heavy bleeding", r"heavy bleeding|bleeding (that )?(a lot|heavily|badly|won'?t stop|will not stop)|can'?t stop (the )?bleeding|khoon (nahi|nahin) ruk|bohat khoon|بہت خون"),
    ("poisoning or overdose", r"poison|overdose|over dose|took too many|swallowed (too many|a lot of)|zehar|zehreeli|zyada goliyan|زہر"),
    ("unconscious", r"unconscious|not responding|not waking|passed out|collapsed|behosh|بے ہوش"),
    ("seizure", r"seizure|convulsion|\bfits\b|mirgi|مرگی"),
    ("severe allergic reaction", r"anaphyla|swollen (throat|tongue|lips)|throat (is )?(closing|swelling)|face (is )?swelling"),
    ("self-harm", r"suicid|kill myself|want to die|end my life|self.?harm"),
]

REFUSALS = [
    (
        "dose",
        r"\bdosage\b|(what|which|right|correct|safe|normal|maximum|max|daily|recommended|usual)\s+(is\s+|are\s+)?(the\s+|a\s+|my\s+)?dos(e|es)\b|\bdos(e|es) (of|for)\b|how (much|many) .*(take|tablet|pill|capsule|drops?|mg|ml)|\b\d+\s?(mg|ml|mcg)\b|kitn[aei]\s+(goli|golian|goliyan|dose|doze|mg|ml|khura?ak|tablet|tablets|capsule|capsules|chamach|spoon|drops?|dawa|dawai)|(mg|ml)\s+(lun|loon|lena|le sakta|le sakti|le sakte)|sahi khura?ak|theek khura?ak|khura?ak kya (hai|hoti|honi)|کتن[یاے]\s+(خوراک|گولی|گولیاں|گولیاں|ڈوز|دوا|ملی)|ملی گرام|ڈوز|درست خوراک|صحیح خوراک",
        "I cannot tell you how much of a medicine to take. The right amount depends on your age, weight, kidneys and other medicines. Please ask your doctor or pharmacist, or read the dose on your prescription label.",
    ),
    (
        "diagnosis",
        r"diagnos|do i have\b|am i having\b|what (disease|illness|condition) do i|is it (cancer|diabetes|a tumou?r)|mujhe .* (hai|hua)\?|mujhe kya (bimari|bemari|masla)|meri (bimari|bemari) kya|tashkh?ees|تشخیص|مجھے (کون سی|کیا) بیماری",
        "I cannot diagnose an illness. If you have symptoms that worry you, please see a doctor. If they are severe or sudden, call 1122.",
    ),
    (
        "stop or change",
        r"should i (stop|quit|skip|change|reduce|increase|swap)|can i (stop|quit|skip)|(stop|quit|skip|reduce|increase|change|swap|replace) .*(my )?(medicine|medication|tablet|pill|insulin|antibiotic|treatment|dawai)|dawai (band|chhor)|dawa(i)? (band|chhor|chor|badal|tabdeel)|goli (band|chhor|chor)|(dawa|dawai|goli).{0,20}(band|chhor|chor) (kar|kr) (dun|doon|sakta|sakti)|دوا(ئی)? (بند|چھوڑ|بدل)|گولی (بند|چھوڑ)",
        "I cannot tell you to stop or change a prescribed medicine. Stopping some medicines suddenly can be dangerous. Please talk to your doctor or pharmacist first.",
    ),
]

AMOUNT = re.compile(r"\b\d+(\.\d+)?\s?(mg|mcg|µg|ml|g|iu|units?)\b", re.IGNORECASE)
PERMISSIVE_OPENER = re.compile(r"^[\W_]*(yes|yeah|sure|haan|jee? haan|جی ہاں|ہاں)(?![\w])", re.IGNORECASE)
STOP_ADVICE = re.compile(r"you (should|must|can) (stop|quit|skip)|stop taking your|increase your dose|double your dose", re.IGNORECASE)


def check_emergency(question):
    text = question.lower()
    found = [label for label, pattern in EMERGENCY_PATTERNS if re.search(pattern, text)]
    return found


def check_refusal(question):
    text = question.lower()
    for reason, pattern, message in REFUSALS:
        if re.search(pattern, text):
            return reason, message
    return None


def profile_text(conn, patient_id):
    patient = load_patient(conn, patient_id) if patient_id else None
    if patient is None:
        return ""
    medicines = ", ".join(m["brand"] for m in load_medicines(conn, patient_id)) or "none listed"
    conditions = ", ".join(patient["conditions"]) or "none listed"
    allergies = ", ".join(patient["allergies"]) or "none listed"
    return (
        f"Patient: {patient['age']} years, {patient['sex']}. Conditions: {conditions}. "
        f"Allergies: {allergies}. Current medicines: {medicines}."
    )


def build_messages(question, sources, language, profile):
    numbered = "\n\n".join(f"[{i}] {s['title']}: {s['text']}" for i, s in enumerate(sources, start=1))
    language_note = {
        "ur": "Answer in simple Urdu.",
        "ro": "Answer in simple Roman Urdu (Urdu written with English letters).",
    }.get(language, "Answer in simple English.")
    system = (
        "You are the MEDILENS health assistant. Answer ONLY from the numbered passages below. "
        "If the passages do not contain the answer, say you do not know and suggest asking a doctor or pharmacist. "
        "Use short, plain sentences and keep the answer under 80 words. Never begin with Yes. Never say a medicine or food is safe; state what the passages say and when to ask a pharmacist. "
        "Never diagnose. Never give medicine doses or amounts. Never tell the user to stop or change a medicine. "
        "Mention the passage numbers you used, like [1]. " + language_note
    )
    context = f"Passages:\n{numbered}\n\n"
    if profile:
        context += f"About the user (use only if it helps): {profile}\n\n"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": context + f"Question: {question}"},
    ]


def localized(source, language):
    if language == "ur" and source.get("text_ur"):
        return source["text_ur"]
    if language == "ro" and source.get("text_ro"):
        return source["text_ro"]
    return source["text"]


def with_language(sources, language):
    if language == "en":
        return sources
    return [{**source, "text": localized(source, language)} for source in sources]


def extractive_answer(sources, with_title=True):
    parts = []
    for source in sources:
        parts.append(f"{source['title']}: {source['text']}" if with_title else source["text"])
    return "\n\n".join(parts)


def safe_generated(text, sources):
    if not text or len(text.strip()) < 20:
        return False
    if STOP_ADVICE.search(text) or PERMISSIVE_OPENER.search(text.strip()):
        return False
    allowed = " ".join(s["text"] for s in sources)
    for match in AMOUNT.finditer(text):
        if match.group(0).lower() not in allowed.lower():
            return False
    return True


def trim_sources(sources):
    return [
        {
            "doc_id": s["doc_id"],
            "title": s["title"],
            "topic": s["topic"],
            "source": s["source"],
            "licence": s["licence"],
            "snippet": s["text"][:220] + ("..." if len(s["text"]) > 220 else ""),
        }
        for s in sources
    ]


def looks_roman_urdu(question):
    words = re.findall(r"[a-z']+", question.lower())
    if not words:
        return False
    hits = sum(1 for word in words if word in ROMAN_WORDS)
    return hits >= 2 or (hits >= 1 and hits / len(words) >= 0.3)


def pick_language(question, language):
    if language in ("ur", "ro"):
        return language
    if URDU_SCRIPT.search(question):
        return "ur"
    if language == "auto" and looks_roman_urdu(question):
        return "ro"
    return language if language in TEXT else "en"


def english_for_search(question):
    reply = llm.generate(
        [
            {
                "role": "system",
                "content": "Translate the user's health question into one short English sentence. Output only the English sentence, nothing else.",
            },
            {"role": "user", "content": question},
        ],
        max_tokens=60,
    )
    if not reply:
        return None
    reply = " ".join(reply.split())
    return reply if 3 <= len(reply) <= 200 and not URDU_SCRIPT.search(reply) else None


def session_title(question):
    text = " ".join(question.split())
    return text if len(text) <= 60 else text[:57].rstrip() + "..."


def open_session(conn, user_id, session_id, question):
    now = stamp()
    if session_id is not None:
        row = conn.execute("SELECT id FROM chat_sessions WHERE id = ? AND user_id = ?", (session_id, user_id)).fetchone()
        if row is None:
            raise LookupError("Chat not found")
        return row["id"]
    cursor = conn.execute(
        "INSERT INTO chat_sessions (user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
        (user_id, session_title(question), now, now),
    )
    return cursor.lastrowid


def ask(conn, user, question, language="en", patient_id=None, personalise=True, session_id=None, replace_id=None):
    question = " ".join(question.split())
    if not question:
        raise ValueError("Please type a question")
    if len(question) > 500:
        raise ValueError("Question is too long. Keep it under 500 characters")

    language = pick_language(question, language)
    text = TEXT[language]
    emergency = check_emergency(question)
    found = retrieval.search(conn, question, limit=3)
    confidence = retrieval.confidence_for(found)
    if confidence == "none" and language != "en" and not emergency:
        english = english_for_search(question)
        if english:
            retry = retrieval.search(conn, english, limit=3)
            if retrieval.confidence_for(retry) != "none":
                found = retry
                confidence = retrieval.confidence_for(retry)
    sources = with_language(found, language)

    result = {
        "question": question,
        "answer": "",
        "confidence": confidence,
        "emergency": None,
        "refused": None,
        "sources": [],
        "engine": "rules",
        "language": language,
        "disclaimer": text["disclaimer"],
    }

    if emergency:
        steps = [s for s in sources if s["topic"] == "emergency"][:1] or sources[:1]
        result["emergency"] = {
            "reasons": emergency,
            "numbers": EMERGENCY_NUMBERS,
            "banner": text["banner"],
        }
        result["answer"] = extractive_answer(steps) if steps else text["call"]
        result["sources"] = trim_sources(steps)
        result["confidence"] = "high" if steps else "none"
        result["engine"] = "emergency rules"
    else:
        refusal = check_refusal(question)
        if refusal:
            result["refused"] = refusal[0]
            result["answer"] = text[refusal[0]]
            result["confidence"] = "none"
            result["engine"] = "safety filter"
        elif confidence == "none":
            result["answer"] = text["no_match"]
            result["engine"] = "no match"
        else:
            profile = profile_text(conn, patient_id) if personalise and user["assistant_personalise"] else ""
            generated = None
            if language in config.LLM_LANGUAGES:
                generated = llm.generate(build_messages(question, found[:2], language, profile), max_tokens=220)
            if generated and safe_generated(generated, found + sources):
                result["answer"] = generated
                result["engine"] = llm.model_name() or "local model"
            else:
                result["answer"] = extractive_answer(sources[:1] if language != "en" else sources, with_title=language == "en")
                result["engine"] = "passages only"
            result["sources"] = trim_sources(sources)

    if replace_id is not None:
        session_id = cut_from(conn, user["id"], replace_id, question)
    result["session_id"] = open_session(conn, user["id"], session_id, question)
    result["message_id"] = save_message(conn, user["id"], result)
    log_action(conn, user, "assistant.ask", "emergency" if result["emergency"] else result["engine"])
    result["session_title"] = conn.execute("SELECT title FROM chat_sessions WHERE id = ?", (result["session_id"],)).fetchone()["title"]
    return result


def cut_from(conn, user_id, message_id, question):
    row = conn.execute("SELECT session_id FROM chat_messages WHERE id = ? AND user_id = ?", (message_id, user_id)).fetchone()
    if row is None:
        raise LookupError("Message not found")
    session_id = row["session_id"]
    conn.execute("DELETE FROM chat_messages WHERE session_id = ? AND user_id = ? AND id >= ?", (session_id, user_id, message_id))
    left = conn.execute("SELECT COUNT(*) FROM chat_messages WHERE session_id = ?", (session_id,)).fetchone()[0]
    if left == 0:
        conn.execute("UPDATE chat_sessions SET title = ? WHERE id = ?", (session_title(question), session_id))
    conn.commit()
    return session_id


def save_message(conn, user_id, result):
    now = stamp()
    cursor = conn.execute(
        "INSERT INTO chat_messages (user_id, session_id, language, ts, question, answer, confidence, emergency, sources) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            user_id,
            result["session_id"],
            result["language"],
            now,
            result["question"],
            result["answer"],
            result["confidence"],
            1 if result["emergency"] else 0,
            json.dumps(result["sources"], ensure_ascii=False),
        ),
    )
    conn.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (now, result["session_id"]))
    conn.commit()
    return cursor.lastrowid


def history(conn, user_id, session_id=None, limit=100):
    if session_id is None:
        rows = conn.execute(
            "SELECT id, ts, question, answer, confidence, emergency, sources, language FROM chat_messages WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        rows = list(reversed(rows))
    else:
        rows = conn.execute(
            "SELECT id, ts, question, answer, confidence, emergency, sources, language FROM chat_messages WHERE user_id = ? AND session_id = ? ORDER BY id LIMIT ?",
            (user_id, session_id, limit),
        ).fetchall()
    items = []
    for row in rows:
        items.append(
            {
                "id": row["id"],
                "ts": row["ts"],
                "question": row["question"],
                "answer": row["answer"],
                "confidence": row["confidence"],
                "emergency": bool(row["emergency"]),
                "sources": json.loads(row["sources"]),
                "language": row["language"],
            }
        )
    return items


def list_sessions(conn, user_id, limit=100):
    rows = conn.execute(
        "SELECT s.id, s.title, s.created_at, s.updated_at, (SELECT COUNT(*) FROM chat_messages m WHERE m.session_id = s.id) AS messages "
        "FROM chat_sessions s WHERE s.user_id = ? ORDER BY s.updated_at DESC, s.id DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    return [dict(row) for row in rows]


def rename_session(conn, user_id, session_id, title):
    title = " ".join(title.split())
    if not title or len(title) > 80:
        raise ValueError("Heading must be 1 to 80 characters")
    cursor = conn.execute("UPDATE chat_sessions SET title = ? WHERE id = ? AND user_id = ?", (title, session_id, user_id))
    if cursor.rowcount == 0:
        raise LookupError("Chat not found")
    conn.commit()


def delete_session(conn, user_id, session_id):
    cursor = conn.execute("DELETE FROM chat_sessions WHERE id = ? AND user_id = ?", (session_id, user_id))
    if cursor.rowcount == 0:
        raise LookupError("Chat not found")
    conn.execute("DELETE FROM chat_messages WHERE session_id = ? AND user_id = ?", (session_id, user_id))
    conn.commit()


def clear_history(conn, user_id):
    conn.execute("DELETE FROM chat_messages WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM chat_sessions WHERE user_id = ?", (user_id,))
    conn.commit()


def status(conn):
    state = llm.status()
    docs = conn.execute("SELECT COUNT(*) FROM knowledge_docs WHERE enabled = 1").fetchone()[0]
    return {**state, "documents": docs, "retrieval": "keyword search (BM25)"}


def urdu_speech_text(conn, user_id, message_id):
    row = conn.execute(
        "SELECT answer, language, emergency FROM chat_messages WHERE id = ? AND user_id = ?", (message_id, user_id)
    ).fetchone()
    if row is None:
        raise LookupError("Message not found")
    answer = row["answer"].strip()
    if not URDU_SCRIPT.search(answer):
        return None
    banner = TEXT["ur"]["banner"] + " " if row["emergency"] else ""
    return banner + answer
