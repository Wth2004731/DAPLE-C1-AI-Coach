import json
from sqlalchemy.orm import Session
from models import DailyPlan, MaterialFile
from ai_client import ask_qwen_text
from prompts.daily_tutor import build_daily_tutor_prompt

def build_day_context(db: Session, day: int):
    plan = db.query(DailyPlan).filter(DailyPlan.day == day).first()
    if not plan:
        return None, ""

    textbook = db.query(MaterialFile).filter(
        MaterialFile.file_type == "textbook"
    ).order_by(MaterialFile.id.desc()).first()

    context = ""
    if textbook and textbook.extracted_text:
        context = textbook.extracted_text[:25000]

    day_plan = {
        "day": plan.day,
        "title": plan.title,
        "pages": plan.pages,
        "exam_part": plan.exam_part,
        "goal": plan.goal,
        "tasks": json.loads(plan.tasks_json or "[]"),
        "ai_tasks": json.loads(plan.ai_tasks_json or "[]"),
        "output_requirement": plan.output_requirement,
        "checklist": json.loads(plan.checklist_json or "[]"),
    }

    return day_plan, context

def explain_day_learning(db: Session, day: int):
    day_plan, context = build_day_context(db, day)

    if not day_plan:
        return None

    prompt = build_daily_tutor_prompt(
        json.dumps(day_plan, ensure_ascii=False),
        context
    )

    return ask_qwen_text(prompt)
