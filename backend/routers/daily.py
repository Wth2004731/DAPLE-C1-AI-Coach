from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json

from database import get_db
from models import DailyPlan, MaterialFile
from schemas import DailyExplainRequest
from ai_client import ask_qwen_text
from prompts.daily_tutor import build_daily_tutor_prompt

router = APIRouter(prefix="/api/daily", tags=["daily"])

@router.post("/explain")
def explain_day(req: DailyExplainRequest, db: Session = Depends(get_db)):
    day = db.query(DailyPlan).filter(DailyPlan.day == req.day).first()
    if not day:
        raise HTTPException(status_code=404, detail="day not found")

    textbook = db.query(MaterialFile).filter(MaterialFile.file_type == "textbook").order_by(MaterialFile.id.desc()).first()
    context = ""
    if textbook and textbook.extracted_text:
        context = textbook.extracted_text[:20000]

    day_plan = {
        "day": day.day,
        "title": day.title,
        "pages": day.pages,
        "exam_part": day.exam_part,
        "goal": day.goal,
        "tasks": json.loads(day.tasks_json or "[]"),
        "ai_tasks": json.loads(day.ai_tasks_json or "[]"),
        "output_requirement": day.output_requirement,
        "checklist": json.loads(day.checklist_json or "[]")
    }

    result = ask_qwen_text(
        build_daily_tutor_prompt(
            json.dumps(day_plan, ensure_ascii=False),
            context
        )
    )

    return {"day": req.day, "explanation": result}
