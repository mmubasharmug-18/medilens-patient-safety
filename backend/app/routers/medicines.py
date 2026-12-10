from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.db import get_db
from app.deps import current_user, owned_patient
from app.services import auth
from app.services.medicines import add_medicine, medicine_view, remove_medicine, update_medicine

router = APIRouter(prefix="/api/medicines", tags=["medicines"])


class NewMedicine(BaseModel):
    brand_id: int
    dose: str = Field(min_length=1, max_length=40)
    frequency: str = Field(min_length=1, max_length=60)
    times: list[str] = Field(default_factory=list, max_length=8)


class MedicineEdit(BaseModel):
    dose: str = Field(min_length=1, max_length=40)
    frequency: str = Field(min_length=1, max_length=60)
    times: list[str] = Field(default_factory=list, max_length=8)


@router.get("")
def list_medicines(patient_id: int = Depends(owned_patient), conn=Depends(get_db)):
    data = medicine_view(conn, patient_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return data


@router.post("", status_code=201)
def create_medicine(
    body: NewMedicine, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)
):
    try:
        new_id = add_medicine(conn, patient_id, body.brand_id, body.dose, body.frequency, body.times)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    data = medicine_view(conn, patient_id)
    added = next((m for m in data["medicines"] if m["id"] == new_id), None)
    auth.log_action(conn, user, "medicine.add", added["brand"] if added else body.brand_id)
    data["added_id"] = new_id
    data["new_alerts"] = [a for a in data["alerts"] if new_id in a["pm_ids"]]
    return data


@router.delete("/{pm_id}", status_code=204)
def delete_medicine(pm_id: int, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)):
    if not remove_medicine(conn, patient_id, pm_id):
        raise HTTPException(status_code=404, detail="Medicine not found")
    auth.log_action(conn, user, "medicine.remove", f"medicine {pm_id}")
    return Response(status_code=204)


@router.put("/{pm_id}")
def edit_medicine(
    pm_id: int, body: MedicineEdit, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)
):
    try:
        update_medicine(conn, patient_id, pm_id, body.dose, body.frequency, body.times)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "medicine.edit", f"medicine {pm_id}")
    return medicine_view(conn, patient_id)
