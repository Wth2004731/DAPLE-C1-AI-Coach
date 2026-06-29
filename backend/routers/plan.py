from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from services.plan_service import list_plan, get_day_plan
from services.plan_guard import guard_daily_plan

router = APIRouter(prefix="/api/plan", tags=["plan"])


@router.get("/")
def get_plan(db: Session = Depends(get_db)):
    """
    Return all daily plans through plan_service.

    Important:
    Do not read DailyPlan rows directly here. plan_service.list_plan()
    applies the backend safety guard before returning data to the frontend.
    """
    days = list_plan(db)
    guarded = guard_daily_plan({"days": days})
    return guarded.get("days", [])


@router.get("/{day}")
def get_day(day: int, db: Session = Depends(get_db)):
    """
    Return one daily plan through plan_service.

    Important:
    Do not read DailyPlan rows directly here. plan_service.get_day_plan()
    applies the backend safety guard before returning data to the frontend.
    """
    result = get_day_plan(db, day)
    if not result:
        raise HTTPException(status_code=404, detail="day not found")
    guarded = guard_daily_plan({"days": [result]})
    days = guarded.get("days", [])
    return days[0] if days else result
