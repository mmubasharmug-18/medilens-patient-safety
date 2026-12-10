from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app.config import COOKIE_NAME, DEMO_ENABLED, DEMO_PASSWORD, DEMO_USERNAME, SESSION_HOURS
from app.db import get_db
from app.deps import current_user
from app.services.sample import ensure_profile
from app.services import auth, security

router = APIRouter(prefix="/api/auth", tags=["auth"])


class Register(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    username: str = Field(min_length=3, max_length=60)
    password: str = Field(min_length=1, max_length=128)
    age: int | None = Field(default=None, ge=0, le=120)
    sex: str | None = Field(default=None, pattern="^(Male|Female)$")


class Login(BaseModel):
    username: str = Field(min_length=1, max_length=60)
    password: str = Field(min_length=1, max_length=128)


class Reset(BaseModel):
    username: str = Field(min_length=1, max_length=60)
    code: str = Field(min_length=4, max_length=20)
    new_password: str = Field(min_length=1, max_length=128)


def client_ip(request):
    forwarded = request.headers.get("x-real-ip")
    if forwarded:
        return forwarded
    return request.client.host if request.client else "local"


def device_of(request):
    return auth.describe_device(request.headers.get("user-agent", ""), client_ip(request))


def set_cookie(response, token):
    response.set_cookie(
        COOKIE_NAME,
        token,
        httponly=True,
        samesite="lax",
        max_age=SESSION_HOURS * 3600,
        path="/",
    )


@router.get("/username-available")
def username_available(name: str, request: Request, conn=Depends(get_db)):
    if not security.username_limiter.allow(client_ip(request)):
        raise HTTPException(status_code=429, detail="Too many attempts. Wait a minute and try again")
    try:
        text = security.check_username(name)
    except ValueError as error:
        return {"available": False, "message": str(error)}
    if auth.username_taken(conn, text):
        return {"available": False, "message": "This username already exists. Choose another name"}
    return {"available": True, "message": "This username is available"}


@router.post("/register", status_code=201)
def register(body: Register, request: Request, response: Response, conn=Depends(get_db)):
    if not security.register_limiter.allow(client_ip(request)):
        raise HTTPException(status_code=429, detail="Too many attempts. Wait a minute and try again")
    try:
        auth.create_user(conn, body.username, body.name, body.password, "user", body.age, body.sex)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    row, token = auth.login(conn, body.username, body.password, device_of(request))
    ensure_profile(conn, row)
    auth.log_action(conn, row, "account.register", row["username"])
    set_cookie(response, token)
    return {"user": auth.public_user(row)}


@router.post("/login")
def login(body: Login, request: Request, response: Response, conn=Depends(get_db)):
    if not security.login_limiter.allow(client_ip(request)):
        auth.log_security(conn, "rate_limited", None, None, body.username, client_ip(request))
        raise HTTPException(status_code=429, detail="Too many attempts. Wait a minute and try again")
    try:
        row, token = auth.login(conn, body.username, body.password, device_of(request))
    except auth.LockedError as error:
        raise HTTPException(status_code=423, detail=str(error))
    except auth.DisabledError as error:
        raise HTTPException(status_code=403, detail=str(error))
    except auth.AuthError as error:
        raise HTTPException(status_code=401, detail=str(error))
    ensure_profile(conn, row)
    set_cookie(response, token)
    return {"user": auth.public_user(row)}


@router.get("/config")
def config():
    return {"demo": DEMO_ENABLED}


@router.post("/demo")
def demo(request: Request, response: Response, conn=Depends(get_db)):
    if not DEMO_ENABLED:
        raise HTTPException(status_code=404, detail="The demo account is turned off")
    if not security.login_limiter.allow(client_ip(request)):
        raise HTTPException(status_code=429, detail="Too many attempts. Wait a minute and try again")
    try:
        row, token = auth.login(conn, DEMO_USERNAME, DEMO_PASSWORD, device_of(request))
    except auth.DisabledError as error:
        raise HTTPException(status_code=403, detail=str(error))
    except auth.AuthError:
        raise HTTPException(status_code=404, detail="The demo account is not available")
    ensure_profile(conn, row)
    set_cookie(response, token)
    return {"user": auth.public_user(row)}


@router.post("/logout", status_code=204)
def logout(user=Depends(current_user), conn=Depends(get_db)):
    auth.logout(conn, user)
    result = Response(status_code=204)
    result.delete_cookie(COOKIE_NAME, path="/")
    return result


@router.get("/me")
def me(user=Depends(current_user), conn=Depends(get_db)):
    ensure_profile(conn, user)
    return {"user": auth.public_user(user)}


@router.post("/reset", status_code=204)
def reset(body: Reset, request: Request, conn=Depends(get_db)):
    if not security.login_limiter.allow(client_ip(request)):
        raise HTTPException(status_code=429, detail="Too many attempts. Wait a minute and try again")
    try:
        auth.reset_with_code(conn, body.username, body.code, body.new_password)
    except auth.AuthError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return Response(status_code=204)
