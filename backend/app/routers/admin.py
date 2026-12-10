from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.db import get_db
from app.deps import require_admin
from app.services import admin as service
from app.services import llm

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


class NewUser(BaseModel):
    username: str = Field(min_length=3, max_length=60)
    name: str = Field(min_length=1, max_length=60)
    password: str = Field(min_length=1, max_length=128)
    role: str = "user"


class RoleChange(BaseModel):
    role: str


class InteractionEdit(BaseModel):
    severity: str
    effect: str = Field(min_length=1, max_length=400)
    advice: str = Field(min_length=1, max_length=400)
    organs: str = Field(default="", max_length=60)


class InteractionNew(InteractionEdit):
    salt_a_id: int
    salt_b_id: int


class Verify(BaseModel):
    verified: bool = True
    source: str = Field(default="", max_length=200)


class BrandNew(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    salt_id: int
    strength: str = Field(min_length=1, max_length=30)
    form: str = Field(min_length=1, max_length=30)


class DocBody(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    topic: str
    source: str = Field(min_length=1, max_length=200)
    licence: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=20000)
    body_ur: str = Field(default="", max_length=20000)
    body_ro: str = Field(default="", max_length=20000)
    enabled: bool = True


class RestoreBody(BaseModel):
    name: str


def _run(action, *args):
    try:
        return action(*args)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/dashboard")
def dashboard(conn=Depends(get_db)):
    return service.dashboard(conn)


@router.get("/users")
def users(q: str = "", status: str = "", conn=Depends(get_db)):
    return {"users": service.list_users(conn, q, status)}


@router.post("/users", status_code=201)
def create_user(body: NewUser, admin=Depends(require_admin), conn=Depends(get_db)):
    new_id = _run(service.create_user, conn, admin, body.username, body.name, body.password, body.role)
    return {"id": new_id, "users": service.list_users(conn)}


@router.get("/users/{user_id}")
def user_detail(user_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    return _run(service.user_detail, conn, user_id, admin)


@router.post("/users/{user_id}/disable")
def disable(user_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.set_status, conn, admin, user_id, True)
    return {"users": service.list_users(conn)}


@router.post("/users/{user_id}/enable")
def enable(user_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.set_status, conn, admin, user_id, False)
    return {"users": service.list_users(conn)}


@router.post("/users/{user_id}/unlock")
def unlock(user_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.unlock, conn, admin, user_id)
    return {"users": service.list_users(conn)}


@router.post("/users/{user_id}/role")
def role(user_id: int, body: RoleChange, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.set_role, conn, admin, user_id, body.role)
    return {"users": service.list_users(conn)}


@router.post("/users/{user_id}/reset-code")
def reset_code(user_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    code = _run(service.issue_code, conn, admin, user_id)
    return {"code": code, "valid_hours": 24}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.delete_user, conn, admin, user_id)
    return {"users": service.list_users(conn)}


@router.get("/activity")
def activity(
    user_id: int | None = None,
    action: str = "",
    date_from: str = "",
    date_to: str = "",
    limit: int = 200,
    conn=Depends(get_db),
):
    return {"rows": service.activity(conn, user_id, action, date_from, date_to, max(1, min(limit, 1000)))}


@router.get("/activity.csv")
def activity_csv(
    user_id: int | None = None,
    action: str = "",
    date_from: str = "",
    date_to: str = "",
    conn=Depends(get_db),
):
    return Response(
        content=service.activity_csv(conn, user_id, action, date_from, date_to),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=medilens-activity.csv"},
    )


@router.get("/logins")
def logins(conn=Depends(get_db)):
    return {"rows": service.login_history(conn), "sessions": service.active_sessions(conn)}


@router.delete("/sessions/{handle}")
def end_session(handle: int, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.end_session, conn, admin, handle)
    return {"sessions": service.active_sessions(conn)}


@router.get("/security")
def security_log(conn=Depends(get_db)):
    return {"rows": service.security_events(conn)}


@router.get("/drugs")
def drugs(q: str = "", verified: bool | None = None, conn=Depends(get_db)):
    return {
        "interactions": service.list_interactions(conn, q, verified),
        "summary": service.verification_summary(conn),
        "salts": service.list_salts(conn),
    }


@router.put("/drugs/interactions/{interaction_id}")
def edit_interaction(interaction_id: int, body: InteractionEdit, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.update_interaction, conn, admin, interaction_id, body.severity, body.effect, body.advice, body.organs)
    return {"summary": service.verification_summary(conn)}


@router.post("/drugs/interactions/{interaction_id}/verify")
def verify(interaction_id: int, body: Verify, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.verify_interaction, conn, admin, interaction_id, body.verified, body.source)
    return {"summary": service.verification_summary(conn)}


@router.post("/drugs/interactions", status_code=201)
def add_interaction(body: InteractionNew, admin=Depends(require_admin), conn=Depends(get_db)):
    new_id = _run(
        service.add_interaction, conn, admin, body.salt_a_id, body.salt_b_id, body.severity, body.effect, body.advice, body.organs
    )
    return {"id": new_id, "summary": service.verification_summary(conn)}


@router.post("/drugs/brands", status_code=201)
def add_brand(body: BrandNew, admin=Depends(require_admin), conn=Depends(get_db)):
    new_id = _run(service.add_brand, conn, admin, body.name, body.salt_id, body.strength, body.form)
    return {"id": new_id}


@router.get("/knowledge")
def knowledge(conn=Depends(get_db)):
    return {"documents": service.list_knowledge(conn), "topics": list(service.TOPICS)}


@router.post("/knowledge", status_code=201)
def add_doc(body: DocBody, admin=Depends(require_admin), conn=Depends(get_db)):
    new_id = _run(service.add_knowledge, conn, admin, body.title, body.topic, body.source, body.licence, body.body, body.body_ur, body.body_ro)
    return {"id": new_id, "documents": service.list_knowledge(conn)}


@router.put("/knowledge/{doc_id}")
def edit_doc(doc_id: int, body: DocBody, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.update_knowledge, conn, admin, doc_id, body.title, body.topic, body.source, body.licence, body.body, body.enabled, body.body_ur, body.body_ro)
    return {"documents": service.list_knowledge(conn)}


@router.delete("/knowledge/{doc_id}")
def delete_doc(doc_id: int, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.delete_knowledge, conn, admin, doc_id)
    return {"documents": service.list_knowledge(conn)}


@router.post("/knowledge/rebuild")
def rebuild(admin=Depends(require_admin), conn=Depends(get_db)):
    llm.reset()
    return service.rebuild_index(conn, admin)


@router.get("/system")
def system(conn=Depends(get_db)):
    return service.system_health(conn)


@router.post("/system/backup")
def make_backup(admin=Depends(require_admin), conn=Depends(get_db)):
    name = service.backup(conn, admin)
    return {"name": name, "backups": service.list_backups()[:10]}


@router.post("/system/restore")
def restore(body: RestoreBody, admin=Depends(require_admin), conn=Depends(get_db)):
    _run(service.restore, conn, admin, body.name)
    return {"restored": body.name}
