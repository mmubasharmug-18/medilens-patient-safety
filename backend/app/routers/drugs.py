from fastapi import APIRouter, Depends, Query

from app.db import get_db
from app.services.drugs import database_counts, match_drugs, search_drugs

router = APIRouter(prefix="/api/drugs", tags=["drugs"])


@router.get("/search")
def search(q: str = Query(min_length=1, max_length=60), conn=Depends(get_db)):
    return {"query": q, "results": search_drugs(conn, q)}


@router.get("/match")
def match(q: str = Query(min_length=1, max_length=60), conn=Depends(get_db)):
    found = match_drugs(conn, q)
    return {"query": q, **found}


@router.get("/stats")
def stats(conn=Depends(get_db)):
    return database_counts(conn)
