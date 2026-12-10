from fastapi import APIRouter, Depends, HTTPException

from app.db import get_db
from app.deps import owned_patient
from app.services.overview import build_overview

router = APIRouter(prefix="/api", tags=["overview"])


@router.get("/overview")
def overview(patient_id: int = Depends(owned_patient), conn=Depends(get_db)):
    data = build_overview(conn, patient_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return data
