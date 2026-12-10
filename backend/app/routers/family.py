from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.db import get_db
from app.deps import current_user, owned_patient
from app.services import auth, family, reminders

router = APIRouter(prefix="/api", tags=["family"])


class NewPatient(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    age: int = Field(ge=0, le=120)
    sex: str
    conditions: list[str] = Field(default_factory=list, max_length=15)
    allergies: list[str] = Field(default_factory=list, max_length=15)


class DoseMark(BaseModel):
    pm_id: int
    time: str
    date: str
    taken: bool


class Settings(BaseModel):
    ramadan: bool
    suhoor: str = reminders.DEFAULT_SUHOOR
    iftar: str = reminders.DEFAULT_IFTAR


@router.get("/patients")
def patients(user=Depends(current_user), conn=Depends(get_db)):
    return {"patients": family.list_patients(conn, user["id"])}


@router.post("/patients", status_code=201)
def create_patient(body: NewPatient, user=Depends(current_user), conn=Depends(get_db)):
    try:
        new_id = family.create_patient(conn, body.name, body.age, body.sex, body.conditions, body.allergies, user["id"])
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "profile.add", body.name)
    return {"id": new_id, "patients": family.list_patients(conn, user["id"])}


@router.put("/patients/{patient_id}")
def edit_patient(
    body: NewPatient, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)
):
    try:
        family.update_patient(conn, patient_id, body.name, body.age, body.sex, body.conditions, body.allergies)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "profile.edit", body.name)
    return {"patients": family.list_patients(conn, user["id"])}


@router.delete("/patients/{patient_id}", status_code=204)
def delete_patient(patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)):
    try:
        family.delete_patient(conn, patient_id, user["id"])
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    auth.log_action(conn, user, "profile.delete", f"profile {patient_id}")
    return Response(status_code=204)


@router.get("/reminders")
def get_reminders(patient_id: int = Depends(owned_patient), date: str | None = None, conn=Depends(get_db)):
    data = reminders.schedule(conn, patient_id, date)
    if data is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return data


@router.post("/reminders/taken")
def mark_taken(body: DoseMark, patient_id: int = Depends(owned_patient), conn=Depends(get_db)):
    try:
        reminders.mark_dose(conn, patient_id, body.pm_id, body.time, body.date, body.taken)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return reminders.schedule(conn, patient_id, body.date)


@router.put("/reminders/settings")
def put_settings(body: Settings, patient_id: int = Depends(owned_patient), conn=Depends(get_db)):
    try:
        reminders.save_settings(conn, patient_id, body.ramadan, body.suhoor, body.iftar)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return reminders.schedule(conn, patient_id)
