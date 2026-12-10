from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.config import COOKIE_NAME
from app.db import get_db
from app.deps import current_user
from app.services import account, auth, avatar, report

router = APIRouter(prefix="/api/account", tags=["account"])


class ProfileEdit(BaseModel):
    name: str = Field(min_length=1, max_length=60)


class SettingsEdit(BaseModel):
    assistant_personalise: bool


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=1, max_length=128)


class DeleteAccount(BaseModel):
    password: str = Field(min_length=1, max_length=128)


def _cleared():
    result = Response(status_code=204)
    result.delete_cookie(COOKIE_NAME, path="/")
    return result


def _overview(conn, user):
    return {
        "user": auth.public_user(user),
        "sessions": auth.list_sessions(conn, user["id"], user["session_id"]),
        "admin_views": auth.admin_views_for(conn, user["id"]),
        "activity": auth.activity_for(conn, user["id"], 100),
    }


@router.get("")
def get_account(user=Depends(current_user), conn=Depends(get_db)):
    return _overview(conn, user)


@router.put("/profile")
def edit_profile(body: ProfileEdit, user=Depends(current_user), conn=Depends(get_db)):
    try:
        auth.update_profile(conn, user["id"], body.name)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "account.name", body.name)
    return _overview(conn, auth.refreshed(conn, user))


@router.put("/settings")
def edit_settings(body: SettingsEdit, user=Depends(current_user), conn=Depends(get_db)):
    auth.set_assistant_personalise(conn, user["id"], body.assistant_personalise)
    auth.log_action(conn, user, "account.assistant_setting", "on" if body.assistant_personalise else "off")
    return _overview(conn, auth.refreshed(conn, user))


@router.post("/password", status_code=204)
def change_password(body: PasswordChange, user=Depends(current_user), conn=Depends(get_db)):
    try:
        auth.change_password(conn, user, body.current_password, body.new_password)
    except ValueError as error:
        auth.log_security(conn, "password_change_failed", user["id"], user["id"], user["username"], str(error))
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "account.password")
    return Response(status_code=204)


@router.post("/sessions/end-all", status_code=204)
def end_all(user=Depends(current_user), conn=Depends(get_db)):
    auth.end_all_sessions(conn, user["id"])
    auth.log_action(conn, user, "account.sign_out_everywhere")
    return _cleared()


@router.get("/export")
def export_data(user=Depends(current_user), conn=Depends(get_db)):
    auth.log_action(conn, user, "account.export")
    return Response(
        content=account.export_json(conn, user),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=medilens-my-data.json"},
    )


@router.get("/export/pdf")
def export_pdf(user=Depends(current_user), conn=Depends(get_db)):
    auth.log_action(conn, user, "account.export_pdf")
    return Response(
        content=report.build_report_pdf(conn, user),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=medilens-health-report.pdf"},
    )


@router.post("/delete", status_code=204)
def delete_account(body: DeleteAccount, user=Depends(current_user), conn=Depends(get_db)):
    try:
        auth.delete_account(conn, user, body.password)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return _cleared()


@router.get("/avatar")
def get_avatar(user=Depends(current_user)):
    path = avatar.path_for(user["id"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="No picture")
    return FileResponse(path, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=3600"})


@router.put("/avatar")
async def set_avatar(file: UploadFile = File(...), user=Depends(current_user), conn=Depends(get_db)):
    if auth.is_demo(user):
        raise HTTPException(status_code=403, detail="The demo account picture cannot be changed")
    data = await file.read(avatar.MAX_UPLOAD + 1)
    try:
        avatar.save(user["id"], data)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "account.avatar", "set")
    return _overview(conn, auth.refreshed(conn, user))


@router.delete("/avatar")
def delete_avatar(user=Depends(current_user), conn=Depends(get_db)):
    if auth.is_demo(user):
        raise HTTPException(status_code=403, detail="The demo account picture cannot be changed")
    avatar.remove(user["id"])
    auth.log_action(conn, user, "account.avatar", "removed")
    return _overview(conn, auth.refreshed(conn, user))
