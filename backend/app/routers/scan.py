from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.db import get_db
from app.deps import current_user
from app.services import auth
from app.services import ocr, pills
from app.services.prescription import read_prescription

router = APIRouter(prefix="/api", tags=["scan"])


def _image_from(upload):
    data = upload.file.read(ocr.MAX_BYTES + 1)
    try:
        return ocr.load_image(data)
    except ocr.BadImage as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.post("/prescription/read")
def read_prescription_photo(file: UploadFile = File(...), user=Depends(current_user), conn=Depends(get_db)):
    image = _image_from(file)
    try:
        lines = ocr.read_lines(image)
    except ocr.OcrUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error))
    found = read_prescription(conn, lines)
    auth.log_action(conn, user, "prescription.read", f"{len(lines)} lines read")
    return {"lines_read": len(lines), **found}


@router.get("/pills/status")
def pill_status():
    return pills.status()


@router.post("/pills/identify")
def identify_pill(file: UploadFile = File(...), user=Depends(current_user), conn=Depends(get_db)):
    image = _image_from(file)
    try:
        result = pills.identify(conn, image)
        auth.log_action(conn, user, "pill.identify")
        return result
    except ocr.OcrUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error))
