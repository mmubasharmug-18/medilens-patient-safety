from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.db import get_db
from app.deps import current_user
from app.services import assistant, auth, llm, speech

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    language: str = Field(default="en", pattern="^(auto|en|ur|ro)$")
    patient_id: int | None = None
    personalise: bool = True
    session_id: int | None = None
    replace_id: int | None = None


class Heading(BaseModel):
    title: str = Field(min_length=1, max_length=80)


@router.post("/ask")
def ask(body: Question, user=Depends(current_user), conn=Depends(get_db)):
    patient_id = None
    if body.patient_id is not None:
        owned = conn.execute(
            "SELECT 1 FROM patients WHERE id = ? AND user_id = ?", (body.patient_id, user["id"])
        ).fetchone()
        if owned is None:
            raise HTTPException(status_code=404, detail="Patient not found")
        patient_id = body.patient_id
    try:
        return assistant.ask(conn, user, body.question, body.language, patient_id, body.personalise, body.session_id, body.replace_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/history")
def history(session_id: int | None = None, user=Depends(current_user), conn=Depends(get_db)):
    return {"messages": assistant.history(conn, user["id"], session_id)}


@router.get("/sessions")
def sessions(user=Depends(current_user), conn=Depends(get_db)):
    return {"sessions": assistant.list_sessions(conn, user["id"])}


@router.get("/sessions/{session_id}")
def session_messages(session_id: int, user=Depends(current_user), conn=Depends(get_db)):
    found = conn.execute("SELECT id, title FROM chat_sessions WHERE id = ? AND user_id = ?", (session_id, user["id"])).fetchone()
    if found is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {"id": found["id"], "title": found["title"], "messages": assistant.history(conn, user["id"], session_id)}


@router.put("/sessions/{session_id}")
def rename_session(session_id: int, body: Heading, user=Depends(current_user), conn=Depends(get_db)):
    try:
        assistant.rename_session(conn, user["id"], session_id, body.title)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return {"sessions": assistant.list_sessions(conn, user["id"])}


@router.delete("/sessions/{session_id}")
def delete_session(session_id: int, user=Depends(current_user), conn=Depends(get_db)):
    try:
        assistant.delete_session(conn, user["id"], session_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    auth.log_action(conn, user, "assistant.delete_chat", f"chat {session_id}")
    return {"sessions": assistant.list_sessions(conn, user["id"])}


@router.delete("/history", status_code=204)
def clear(user=Depends(current_user), conn=Depends(get_db)):
    assistant.clear_history(conn, user["id"])
    auth.log_action(conn, user, "assistant.clear_history")
    return Response(status_code=204)


@router.get("/status")
def status(user=Depends(current_user), conn=Depends(get_db)):
    result = assistant.status(conn)
    llm.warm_async()
    return result


@router.get("/messages/{message_id}/speech")
def message_speech(message_id: int, user=Depends(current_user), conn=Depends(get_db)):
    try:
        text = assistant.urdu_speech_text(conn, user["id"], message_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    if not text:
        raise HTTPException(status_code=503, detail="Only Urdu answers can be read by the server voice")
    try:
        audio, media_type = speech.synthesize(text, "ur")
    except speech.SpeechUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error))
    return Response(content=audio, media_type=media_type, headers={"Cache-Control": "no-store"})
