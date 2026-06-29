from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import ErrorNote
from services.error_service import list_errors, group_errors, get_error_stats

router = APIRouter(prefix="/api/errors", tags=["errors"])

@router.get("/")
def api_list_errors(db: Session = Depends(get_db)):
    return list_errors(db)

@router.get("/grouped")
def api_grouped_errors(db: Session = Depends(get_db)):
    return group_errors(db)

@router.get("/stats")
def api_error_stats(db: Session = Depends(get_db)):
    return get_error_stats(db)

@router.post("/{error_id}/review")
def review_error(error_id: int, mastered: bool = False, db: Session = Depends(get_db)):
    e = db.query(ErrorNote).filter(ErrorNote.id == error_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="error not found")

    e.review_count += 1
    e.mastered = mastered
    db.commit()

    return {
        "status": "ok",
        "error_id": error_id,
        "review_count": e.review_count,
        "mastered": e.mastered
    }
