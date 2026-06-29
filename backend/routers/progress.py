from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from schemas import ProgressUpdateRequest
from models import Progress, Submission, ErrorNote

router = APIRouter(prefix="/api/progress", tags=["progress"])

@router.post("/update")
def update_progress(req: ProgressUpdateRequest, db: Session = Depends(get_db)):
    row = Progress(
        day=req.day,
        task_name=req.task_name,
        completed=req.completed,
        time_spent_minutes=req.time_spent_minutes,
        reflection=req.reflection
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return {"status": "ok", "progress_id": row.id}

@router.get("/overview")
def progress_overview(db: Session = Depends(get_db)):
    total_tasks = db.query(Progress).count()
    completed_tasks = db.query(Progress).filter(Progress.completed == True).count()
    writing_count = db.query(Submission).filter(Submission.skill == "writing").count()
    speaking_count = db.query(Submission).filter(Submission.skill == "speaking").count()
    reading_count = db.query(Submission).filter(Submission.skill == "reading").count()
    listening_count = db.query(Submission).filter(Submission.skill == "listening").count()
    error_count = db.query(ErrorNote).count()

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate": completed_tasks / total_tasks if total_tasks else 0,
        "submissions": {
            "writing": writing_count,
            "speaking": speaking_count,
            "reading": reading_count,
            "listening": listening_count
        },
        "error_count": error_count
    }
