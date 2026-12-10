from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.db import get_db
from app.deps import current_user, owned_patient
from app.services import auth
from app.services import labs as lab_service
from app.services import ocr
from app.services.overview import load_patient

router = APIRouter(prefix="/api/labs", tags=["labs"])


class LabRow(BaseModel):
    test: str
    value: float
    unit: str | None = None
    ref_low: float | None = None
    ref_high: float | None = None


class LabSave(BaseModel):
    results: list[LabRow] = Field(min_length=1, max_length=40)
    taken_on: str | None = None


def _payload(conn, patient_id):
    patient = load_patient(conn, patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    results = lab_service.get_labs(conn, patient_id)
    return {"results": results, "summary": lab_service.lab_summary(results), "sex": patient["sex"]}


@router.get("/catalog")
def catalog():
    return lab_service.catalog()


@router.get("")
def get_labs(patient_id: int = Depends(owned_patient), conn=Depends(get_db)):
    return _payload(conn, patient_id)


@router.post("/parse")
def parse_report(file: UploadFile = File(...), user=Depends(current_user), conn=Depends(get_db)):
    data = file.file.read(ocr.MAX_BYTES + 1)
    try:
        if ocr.is_pdf(data):
            lines = ocr.read_pdf(data)
            source = "pdf"
        else:
            lines = ocr.read_lines(ocr.load_image(data))
            source = "image"
    except ocr.BadImage as error:
        raise HTTPException(status_code=400, detail=str(error))
    except ocr.OcrUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error))
    rows = lab_service.parse_lines(lines)
    auth.log_action(conn, user, "lab.upload", f"{source}, {len(rows)} values found")
    return {"source": source, "lines_read": len(lines), "rows": rows}


@router.post("", status_code=201)
def save_labs(
    body: LabSave, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)
):
    try:
        lab_service.save_labs(conn, patient_id, [row.model_dump() for row in body.results], body.taken_on)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    auth.log_action(conn, user, "lab.save", f"{len(body.results)} values")
    return _payload(conn, patient_id)


@router.delete("/{test_key}", status_code=204)
def delete_lab(test_key: str, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)):
    if not lab_service.delete_lab(conn, patient_id, test_key):
        raise HTTPException(status_code=404, detail="Result not found")
    auth.log_action(conn, user, "lab.delete", test_key)
