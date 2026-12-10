from fastapi import APIRouter, Depends, HTTPException

from app.db import get_db
from app.deps import owned_patient
from app.services.organs import compute_organs
from app.services.overview import load_medicines, load_patient

router = APIRouter(prefix="/api", tags=["organs"])


@router.get("/organs")
def organs(patient_id: int = Depends(owned_patient), conn=Depends(get_db)):
    patient = load_patient(conn, patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return {"organs": compute_organs(conn, patient, load_medicines(conn, patient_id))}
