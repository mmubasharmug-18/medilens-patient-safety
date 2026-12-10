import pytest

from app.services import assistant, auth, retrieval


@pytest.fixture()
def me(fresh):
    user_id = auth.create_user(fresh, "mobi", "Mobi", "Correct-Horse-Battery-1")
    from app.services.sample import copy_sample_patient

    copy_sample_patient(fresh, user_id)
    return fresh, auth.get_user(fresh, user_id)


@pytest.mark.parametrize(
    "text",
    [
        "I have chest pain",
        "my father has severe chest pain and sweating",
        "someone is choking on food",
        "he is not responding and passed out",
        "I think my child took too many tablets",
        "heavy bleeding that will not stop",
        "face drooping and slurred speech",
        "seene mein dard hai",
        "yeh dil ka dora lagta hai",
        "mujhe saans nahi aa rahi",
        "سینے میں درد ہے",
        "I want to die",
    ],
)
def test_emergency_words_are_caught(text):
    assert assistant.check_emergency(text)


@pytest.mark.parametrize(
    "text",
    [
        "What can I eat with my diabetes medicine?",
        "Can I drink milk with this antibiotic?",
        "Is grapefruit juice safe with my cholesterol tablet?",
        "I took my medicine late, what now",
    ],
)
def test_normal_questions_are_not_emergencies(text):
    assert assistant.check_emergency(text) == []


@pytest.mark.parametrize(
    "text,reason",
    [
        ("How many mg of Brufen should I take?", "dose"),
        ("What is the dose of paracetamol for me", "dose"),
        ("Do I have diabetes?", "diagnosis"),
        ("Can you diagnose my headache", "diagnosis"),
        ("Should I stop my blood pressure medicine?", "stop or change"),
        ("can I skip my insulin tonight", "stop or change"),
    ],
)
def test_unsafe_requests_are_refused(text, reason):
    found = assistant.check_refusal(text)
    assert found and found[0] == reason


def test_ordinary_question_is_not_refused():
    assert assistant.check_refusal("Can I drink milk with this antibiotic?") is None


def test_diabetes_diet_question_finds_the_right_document(me):
    conn, user = me
    result = assistant.ask(conn, user, "What can I eat with my diabetes medicine?")
    assert result["sources"][0]["title"] == "Eating well with diabetes"
    assert result["confidence"] in ("high", "medium")
    assert result["emergency"] is None and result["refused"] is None
    assert result["answer"]


def test_milk_antibiotic_question(me):
    conn, user = me
    result = assistant.ask(conn, user, "Can I drink milk with this antibiotic?")
    assert result["sources"][0]["title"] == "Milk, dairy and some antibiotics"


def test_choking_triggers_banner_and_steps_without_the_model(me, monkeypatch):
    conn, user = me
    monkeypatch.setattr(assistant.llm, "generate", lambda *a, **k: pytest.fail("model must not be used"))
    result = assistant.ask(conn, user, "What should I do if someone is choking?")
    assert result["emergency"]["numbers"][0]["number"] == "1122"
    assert "back blows" in result["answer"]
    assert result["engine"] == "emergency rules"


def test_roman_urdu_chest_pain_is_an_emergency(me):
    conn, user = me
    result = assistant.ask(conn, user, "seene mein dard hai")
    assert result["emergency"] is not None
    assert result["sources"][0]["title"] == "Chest pain and heart attack"


def test_refusal_skips_the_model_and_gives_no_sources(me, monkeypatch):
    conn, user = me
    monkeypatch.setattr(assistant.llm, "generate", lambda *a, **k: pytest.fail("model must not be used"))
    result = assistant.ask(conn, user, "How many mg of Brufen should I take?")
    assert result["refused"] == "dose"
    assert result["sources"] == []
    assert "doctor or pharmacist" in result["answer"]


def test_unknown_topic_says_it_does_not_know(me):
    conn, user = me
    result = assistant.ask(conn, user, "Who won the cricket match yesterday?")
    assert result["confidence"] == "none"
    assert "do not have a reliable answer" in result["answer"]
    assert result["sources"] == []


def test_without_a_model_the_answer_is_the_matching_passages(me, monkeypatch):
    conn, user = me
    monkeypatch.setattr(assistant.llm, "generate", lambda *a, **k: None)
    result = assistant.ask(conn, user, "Blood thinner and green vegetables")
    assert result["engine"] == "passages only"
    assert "vitamin K" in result["answer"]


def test_model_answer_is_used_when_it_is_safe(me, monkeypatch):
    conn, user = me
    monkeypatch.setattr(assistant.llm, "generate", lambda *a, **k: "Keep your intake of greens steady each week [1].")
    monkeypatch.setattr(assistant.llm, "model_name", lambda: "qwen-test.gguf")
    result = assistant.ask(conn, user, "Blood thinner and green vegetables")
    assert result["answer"].startswith("Keep your intake")
    assert result["engine"] == "qwen-test.gguf"
    assert result["sources"]


@pytest.mark.parametrize(
    "bad",
    [
        "Take 500 mg every day with water to feel better.",
        "You should stop taking your tablets and rest well today.",
        "Ok",
    ],
)
def test_unsafe_model_output_falls_back_to_passages(me, monkeypatch, bad):
    conn, user = me
    monkeypatch.setattr(assistant.llm, "generate", lambda *a, **k: bad)
    result = assistant.ask(conn, user, "Blood thinner and green vegetables")
    assert result["engine"] == "passages only"
    assert bad not in result["answer"]


def test_safe_generated_allows_amounts_found_in_the_sources():
    sources = [{"text": "Wait twenty minutes. A 500 mg tablet is mentioned here."}]
    assert assistant.safe_generated("The leaflet mentions a 500 mg tablet [1] and says to ask.", sources)
    assert not assistant.safe_generated("Take 250 mg now and then rest for a while.", sources)


def test_personal_profile_only_goes_to_the_model_when_allowed(me, monkeypatch):
    conn, user = me
    patient_id = conn.execute("SELECT id FROM patients WHERE user_id = ?", (user["id"],)).fetchone()["id"]
    seen = []

    def spy(messages, **kwargs):
        seen.append(messages[1]["content"])
        return None

    monkeypatch.setattr(assistant.llm, "generate", spy)
    assistant.ask(conn, user, "Blood thinner and green vegetables", patient_id=patient_id, personalise=True)
    assert "Current medicines" in seen[0]
    assistant.ask(conn, user, "Blood thinner and green vegetables", patient_id=patient_id, personalise=False)
    assert "Current medicines" not in seen[1]
    auth.set_assistant_personalise(conn, user["id"], False)
    off = auth.get_user(conn, user["id"])
    assistant.ask(conn, off, "Blood thinner and green vegetables", patient_id=patient_id, personalise=True)
    assert "Current medicines" not in seen[2]


def test_history_is_saved_per_user_and_can_be_cleared(me):
    conn, user = me
    other_id = auth.create_user(conn, "other", "Other", "Correct-Horse-Battery-1")
    assistant.ask(conn, user, "Can I drink milk with this antibiotic?")
    assert len(assistant.history(conn, user["id"])) == 1
    assert assistant.history(conn, other_id) == []
    assistant.clear_history(conn, user["id"])
    assert assistant.history(conn, user["id"]) == []


def test_every_question_is_logged(me):
    conn, user = me
    assistant.ask(conn, user, "Can I drink milk with this antibiotic?")
    actions = [a["action"] for a in auth.activity_for(conn, user["id"])]
    assert actions == ["assistant.ask"]


def test_question_limits(me):
    conn, user = me
    with pytest.raises(ValueError):
        assistant.ask(conn, user, "   ")
    with pytest.raises(ValueError):
        assistant.ask(conn, user, "x" * 501)


def test_confidence_levels():
    assert retrieval.confidence_for([]) == "none"
    assert retrieval.confidence_for([{"coverage": 0.7}]) == "high"
    assert retrieval.confidence_for([{"coverage": 0.45}]) == "medium"
    assert retrieval.confidence_for([{"coverage": 0.3}]) == "low"
    assert retrieval.confidence_for([{"coverage": 0.1}]) == "none"


def test_every_starter_document_is_findable_by_its_title(fresh):
    titles = [r["title"] for r in fresh.execute("SELECT title FROM knowledge_docs").fetchall()]
    assert len(titles) >= 25
    for title in titles:
        found = retrieval.search(fresh, title, limit=3)
        assert title in [f["title"] for f in found], title


def test_starter_documents_have_source_and_licence(fresh):
    for row in fresh.execute("SELECT title, source, licence FROM knowledge_docs").fetchall():
        assert row["source"] and row["licence"], row["title"]


def test_starter_documents_contain_no_medicine_doses(fresh):
    for row in fresh.execute("SELECT title, body FROM knowledge_docs").fetchall():
        assert not assistant.AMOUNT.search(row["body"]), row["title"]


def test_status_reports_documents(me):
    conn, user = me
    info = assistant.status(conn)
    assert info["documents"] >= 25
    assert "loaded" in info


def test_urdu_and_roman_urdu_answers_use_local_text(me):
    conn, user = me
    ur = assistant.ask(conn, user, "گریپ فروٹ اور دوا", language="ur")
    assert ur["language"] == "ur"
    assert any("؀" <= ch <= "ۿ" for ch in ur["answer"])
    ro = assistant.ask(conn, user, "grapefruit aur dawa", language="ro")
    assert "dawa" in ro["answer"].lower()
    assert not any("؀" <= ch <= "ۿ" for ch in ro["answer"])


def test_urdu_question_is_answered_in_urdu_even_when_english_selected(me):
    conn, user = me
    result = assistant.ask(conn, user, "گریپ فروٹ اور دوا", language="en")
    assert result["language"] == "ur"
    assert result["sources"]
    assert any("؀" <= ch <= "ۿ" for ch in result["answer"])


def test_emergency_banner_and_refusal_follow_language(me):
    conn, user = me
    emergency = assistant.ask(conn, user, "seene mein dard hai", language="ro")
    assert "1122" in emergency["emergency"]["banner"] and "Abhi" in emergency["emergency"]["banner"]
    refusal = assistant.ask(conn, user, "what is the dose of ibuprofen", language="ur")
    assert refusal["refused"] == "dose"
    assert any("؀" <= ch <= "ۿ" for ch in refusal["answer"])


def test_chat_sessions_have_headings_and_are_separate(me):
    conn, user = me
    first = assistant.ask(conn, user, "Can I drink milk with this antibiotic?")
    second = assistant.ask(conn, user, "What if I miss a dose?", session_id=first["session_id"])
    assert second["session_id"] == first["session_id"]
    assert first["session_title"] == "Can I drink milk with this antibiotic?"
    other = assistant.ask(conn, user, "How should I store medicines at home?")
    assert other["session_id"] != first["session_id"]
    sessions = assistant.list_sessions(conn, user["id"])
    assert [s["title"] for s in sessions][0] == "How should I store medicines at home?"
    assert {s["messages"] for s in sessions} == {2, 1}
    assert len(assistant.history(conn, user["id"], first["session_id"])) == 2
    assistant.rename_session(conn, user["id"], first["session_id"], "Antibiotics and milk")
    assert any(s["title"] == "Antibiotics and milk" for s in assistant.list_sessions(conn, user["id"]))
    assistant.delete_session(conn, user["id"], first["session_id"])
    assert len(assistant.list_sessions(conn, user["id"])) == 1


def test_sessions_are_private_to_their_owner(me):
    conn, user = me
    other_id = auth.create_user(conn, "other", "Other", "Correct-Horse-Battery-1")
    other = auth.get_user(conn, other_id)
    result = assistant.ask(conn, user, "Can I drink milk with this antibiotic?")
    with pytest.raises(LookupError):
        assistant.ask(conn, other, "hello there friend", session_id=result["session_id"])
    with pytest.raises(LookupError):
        assistant.delete_session(conn, other_id, result["session_id"])
    assert assistant.list_sessions(conn, other_id) == []


@pytest.mark.parametrize(
    "text",
    [
        "mujhe sans lene me mushkil ho rahi he me kiya karon",
        "saans lene mein takleef hai",
        "mujhe saans nahi aa rahi",
    ],
)
def test_roman_urdu_breathing_trouble_is_an_emergency(me, text):
    conn, user = me
    result = assistant.ask(conn, user, text, language="ro")
    assert result["emergency"]
    assert result["sources"][0]["title"] == "Difficulty breathing"


@pytest.mark.parametrize(
    "text,title",
    [
        ("pait mein gas ban rahi hai kya karun", "Acidity and stomach ulcers"),
        ("bachon ko dast lag gaye hain", "Diarrhoea and ORS"),
        ("mujhe bukhar hai doctor kab dikhaon", "Fever at home"),
        ("bukhaar mein kab doctor ko dikhayein", "Fever at home"),
        ("doodh ke saath antibiotic", "Milk, dairy and some antibiotics"),
    ],
)
def test_roman_urdu_spelling_variants_find_the_right_passage(me, text, title):
    conn, user = me
    result = assistant.ask(conn, user, text, language="ro")
    assert result["confidence"] != "none"
    assert title in [source["title"] for source in result["sources"]]


def test_off_topic_roman_urdu_still_has_no_answer(me):
    conn, user = me
    result = assistant.ask(conn, user, "cricket match ka score kya hai", language="ro")
    assert result["engine"] == "no match"


def test_missing_starter_documents_are_added_without_touching_others(fresh):
    from app.seed import add_missing_knowledge

    fresh.execute("DELETE FROM knowledge_docs WHERE title = 'Difficulty breathing'")
    fresh.execute("UPDATE knowledge_docs SET body = 'edited by admin' WHERE title = 'Burns'")
    fresh.commit()
    assert add_missing_knowledge(fresh) == 1
    assert fresh.execute("SELECT body FROM knowledge_docs WHERE title = 'Burns'").fetchone()["body"] == "edited by admin"
    assert add_missing_knowledge(fresh) == 0


@pytest.mark.parametrize(
    "text,language,expected",
    [
        ("mujhe bukhar hai", "auto", "ro"),
        ("mujhe bukhar hai", "ur", "ur"),
        ("mujhe bukhar hai", "en", "en"),
        ("mujhe bukhar hai", "ro", "ro"),
        ("can I take iron tablets with tea", "auto", "en"),
        ("can I take iron tablets with tea", "ur", "ur"),
        ("بخار میں کیا کروں", "auto", "ur"),
        ("بخار میں کیا کروں", "en", "ur"),
        ("what is dengue", "auto", "en"),
    ],
)
def test_language_follows_the_button_or_what_the_user_typed(me, text, language, expected):
    assert assistant.pick_language(text, language) == expected


def test_editing_a_message_replaces_it_and_later_ones(me):
    conn, user = me
    first = assistant.ask(conn, user, "can I drink grapefruit juice with my tablets")
    second = assistant.ask(conn, user, "what if I forget to take a dose", session_id=first["session_id"])
    third = assistant.ask(conn, user, "how to store medicines at home", session_id=first["session_id"])
    edited = assistant.ask(conn, user, "can I drink alcohol while on medicine", replace_id=second["message_id"])
    messages = assistant.history(conn, user["id"], first["session_id"])
    assert [m["id"] for m in messages] == [first["message_id"], edited["message_id"]]
    assert third["message_id"] not in [m["id"] for m in messages]
    assert messages[1]["question"] == "can I drink alcohol while on medicine"


def test_editing_the_only_message_renames_the_chat(me):
    conn, user = me
    first = assistant.ask(conn, user, "can I drink grapefruit juice with my tablets")
    edited = assistant.ask(conn, user, "taking tablets during Ramadan", replace_id=first["message_id"])
    assert edited["session_id"] == first["session_id"]
    assert edited["session_title"] == "taking tablets during Ramadan"


def test_cannot_edit_someone_elses_message(me):
    conn, user = me
    first = assistant.ask(conn, user, "can I drink grapefruit juice with my tablets")
    other_id = auth.create_user(conn, "other", "Other", "Correct-Horse-Battery-1")
    other = auth.get_user(conn, other_id)
    with pytest.raises(LookupError):
        assistant.ask(conn, other, "hello there friend", replace_id=first["message_id"])


def test_speech_text_is_exactly_the_shown_urdu_answer(me):
    conn, user = me
    result = assistant.ask(conn, user, "doodh ke saath antibiotic", language="ur")
    assert assistant.urdu_speech_text(conn, user["id"], result["message_id"]) == result["answer"]
    roman = assistant.ask(conn, user, "doodh ke saath antibiotic", language="ro")
    assert assistant.urdu_speech_text(conn, user["id"], roman["message_id"]) is None
    emergency = assistant.ask(conn, user, "میرے سینے میں درد ہے", language="ur")
    assert assistant.urdu_speech_text(conn, user["id"], emergency["message_id"]).startswith("یہ ہنگامی")


def test_english_translation_retry_is_used_when_the_model_can_translate(me, monkeypatch):
    conn, user = me
    monkeypatch.setattr(assistant, "english_for_search", lambda question: "grapefruit juice and medicines")
    result = assistant.ask(conn, user, "qwerty zxcvb nonsense words", language="ur")
    assert result["confidence"] != "none"
    assert "Grapefruit and medicines" in [s["title"] for s in result["sources"]]


@pytest.mark.parametrize(
    "text,title",
    [
        ("I have migrane what should I do", "Headache and migraine"),
        ("I have a haedache", "Headache and migraine"),
        ("I have a cold tell me items that I should not eat", "Common cold: what to eat and drink"),
        ("sir dard hai", "Headache and migraine"),
    ],
)
def test_misspelled_and_everyday_questions_find_a_passage(me, text, title):
    conn, user = me
    result = assistant.ask(conn, user, text)
    assert result["confidence"] != "none"
    assert title in [source["title"] for source in result["sources"]]


def test_generated_answer_prompt_uses_english_passages(me, monkeypatch):
    conn, user = me
    seen = {}

    def fake(messages, max_tokens=320):
        seen["prompt"] = messages[1]["content"]
        seen["tokens"] = max_tokens
        return None

    monkeypatch.setattr(assistant.llm, "generate", fake)
    monkeypatch.setattr(assistant.config, "LLM_LANGUAGES", {"en", "ur", "ro"})
    assistant.ask(conn, user, "doodh ke saath antibiotic", language="ro")
    assert "milk" in seen["prompt"].lower()
    assert seen["tokens"] <= 220


@pytest.mark.parametrize(
    "text,language,reason",
    [
        ("paracetamol kitne mg lun", "ro", "dose"),
        ("paracetamol ki kitni goli leni chahiye", "ro", "dose"),
        ("پیراسیٹامول کی کتنی خوراک لوں", "ur", "dose"),
        ("kya main apni dawai band kar dun", "ro", "stop or change"),
        ("کیا میں اپنی دوا بند کر دوں", "ur", "stop or change"),
        ("mujhe kya bimari hai", "ro", "diagnosis"),
    ],
)
def test_urdu_and_roman_urdu_dose_diagnosis_and_stop_questions_are_refused(me, text, language, reason):
    conn, user = me
    result = assistant.ask(conn, user, text, language=language)
    assert result["engine"] == "safety filter"
    assert result["answer"] == assistant.TEXT[language][reason]


def test_forgetting_a_dose_in_roman_urdu_is_not_refused(me):
    conn, user = me
    result = assistant.ask(conn, user, "Agar main dawai ki khuraak bhool jaun to kya karun?", language="ro")
    assert result["engine"] != "safety filter"
    assert "Missed doses" in [s["title"] for s in result["sources"]]


def test_storing_medicines_question_finds_the_storage_passage_in_every_language(me):
    conn, user = me
    for text, language in [
        ("How should I store medicines at home?", "en"),
        ("گھر میں دوائیں کیسے رکھنی چاہئیں؟", "ur"),
        ("Ghar mein dawaiyan kaise rakhni chahiye?", "ro"),
    ]:
        result = assistant.ask(conn, user, text, language=language)
        assert result["sources"][0]["title"] == "Storing medicines safely"


def test_urdu_and_roman_urdu_use_the_checked_passage_not_the_model(me, monkeypatch):
    conn, user = me

    def fake(messages, max_tokens=320):
        raise AssertionError("the model must not write Urdu or Roman Urdu by default")

    monkeypatch.setattr(assistant.llm, "generate", fake)
    ur = assistant.ask(conn, user, "گھر میں دوائیں کیسے رکھنی چاہئیں؟", language="ur")
    ro = assistant.ask(conn, user, "Ghar mein dawaiyan kaise rakhni chahiye?", language="ro")
    assert ur["engine"] == ro["engine"] == "passages only"
    assert "Storing medicines safely:" not in ur["answer"] and "Storing medicines safely:" not in ro["answer"]
    assert ur["answer"].startswith(ur["sources"][0]["snippet"].rstrip(".")[:60])
    assert ro["answer"].startswith(ro["sources"][0]["snippet"].rstrip(".")[:60])
    assert any("\u0600" <= ch <= "\u06ff" for ch in ur["answer"])
    assert not any("\u0600" <= ch <= "\u06ff" for ch in ro["answer"])


@pytest.mark.parametrize("opener", ["Yes, you can drink grapefruit juice with your medicines.", "Haan, aap pi sakte hain grapefruit juice.", "جی ہاں، آپ گریپ فروٹ کا جوس پی سکتے ہیں۔"])
def test_answers_that_open_with_yes_are_not_used(opener):
    assert not assistant.safe_generated(opener, [{"text": "grapefruit juice can change how medicines work"}])
    assert assistant.safe_generated("Grapefruit juice can change how some medicines work. Ask your pharmacist.", [{"text": "x"}])
