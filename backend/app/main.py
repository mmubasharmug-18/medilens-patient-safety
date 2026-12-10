from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.config import APP_VERSION
from app.deps import current_user
from app.routers import (
    account,
    admin,
    assistant,
    auth,
    check,
    drugs,
    family,
    graph,
    health,
    labs,
    medicines,
    organs,
    overview,
    scan,
)
from app.db import connect
from app.seed import ensure_database
from app.services.demo import ensure_demo_account


@asynccontextmanager
async def lifespan(app):
    ensure_database()
    conn = connect()
    try:
        ensure_demo_account(conn)
    finally:
        conn.close()
    yield


app = FastAPI(title="MEDILENS API", version=APP_VERSION, lifespan=lifespan)

protected = [Depends(current_user)]

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(account.router)
app.include_router(admin.router)
app.include_router(assistant.router)
app.include_router(overview.router, dependencies=protected)
app.include_router(drugs.router, dependencies=protected)
app.include_router(medicines.router, dependencies=protected)
app.include_router(graph.router, dependencies=protected)
app.include_router(labs.router, dependencies=protected)
app.include_router(organs.router, dependencies=protected)
app.include_router(scan.router, dependencies=protected)
app.include_router(check.router, dependencies=protected)
app.include_router(family.router, dependencies=protected)
