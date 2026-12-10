from fastapi import APIRouter, Depends, HTTPException

from app.db import get_db
from app.deps import current_user, owned_patient
from app.services import auth
from app.services.check import check_medicine

router = APIRouter(prefix="/api", tags=["check"])


@router.get("/check")
def check(brand_id: int, patient_id: int = Depends(owned_patient), user=Depends(current_user), conn=Depends(get_db)):
    try:
        result = check_medicine(conn, patient_id, brand_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    auth.log_action(conn, user, "check.run", result["candidate"]["brand"])
    return result
