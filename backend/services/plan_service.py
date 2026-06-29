import json
from sqlalchemy.orm import Session
from models import DailyPlan
from services.plan_guard import guard_daily_plan


def save_daily_plan(db: Session, plan_result: dict):
    guarded_plan = guard_daily_plan(plan_result)

    db.query(DailyPlan).delete()

    for day in guarded_plan.get("days", []):
        db.add(
            DailyPlan(
                day=day.get("day"),
                title=day.get("title", ""),
                pages=day.get("pages", ""),
                exam_part=day.get("exam_part", ""),
                goal=day.get("goal", ""),
                tasks_json=json.dumps(day.get("tasks", []), ensure_ascii=False),
                ai_tasks_json=json.dumps(day.get("ai_tasks", []), ensure_ascii=False),
                output_requirement=day.get("output_requirement", ""),
                estimated_time_minutes=day.get("estimated_time_minutes", 120),
                checklist_json=json.dumps(day.get("checklist", []), ensure_ascii=False),
            )
        )

    db.commit()


def list_plan(db: Session):
    rows = db.query(DailyPlan).order_by(DailyPlan.day.asc()).all()
    raw_days = [format_day_without_guard(row) for row in rows]
    guarded = guard_daily_plan({"days": raw_days})
    return guarded.get("days", [])


def get_day_plan(db: Session, day: int):
    row = db.query(DailyPlan).filter(DailyPlan.day == day).first()
    if not row:
        return None

    raw_day = format_day_without_guard(row)
    guarded = guard_daily_plan({"days": [raw_day]})
    days = guarded.get("days", [])
    return days[0] if days else raw_day


def format_day_without_guard(row: DailyPlan):
    return {
        "id": row.id,
        "day": row.day,
        "title": row.title,
        "pages": row.pages,
        "exam_part": row.exam_part,
        "goal": row.goal,
        "tasks": json.loads(row.tasks_json or "[]"),
        "ai_tasks": json.loads(row.ai_tasks_json or "[]"),
        "output_requirement": row.output_requirement,
        "estimated_time_minutes": row.estimated_time_minutes,
        "checklist": json.loads(row.checklist_json or "[]"),
    }


def format_day(row: DailyPlan):
    raw_day = format_day_without_guard(row)
    guarded = guard_daily_plan({"days": [raw_day]})
    days = guarded.get("days", [])
    return days[0] if days else raw_day
