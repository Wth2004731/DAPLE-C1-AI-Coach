import json
from sqlalchemy.orm import Session
from models import ExamFocus, MaterialAnalysis

SKILL_LABELS = {
    "reading": "阅读理解",
    "writing": "写作",
    "listening": "听力理解",
    "speaking": "口语表达",
}

PRIORITY_ORDER = {
    "very_high": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}

def save_focus_points(db: Session, focus_result: dict):
    db.query(ExamFocus).delete()

    for item in focus_result.get("focus_points", []):
        db.add(
            ExamFocus(
                skill=item.get("skill", ""),
                focus_point=item.get("focus_point", ""),
                priority=item.get("priority", "medium"),
                evidence=json.dumps(
                    {
                        "textbook": item.get("evidence_from_textbook", ""),
                        "sample_exam": item.get("evidence_from_sample_exam", ""),
                    },
                    ensure_ascii=False
                ),
                training_method=item.get("training_method", ""),
                recommended_days=json.dumps(item.get("recommended_days", []), ensure_ascii=False),
            )
        )

    db.add(
        MaterialAnalysis(
            file_id=None,
            analysis_type="exam_focus",
            result_json=json.dumps(focus_result, ensure_ascii=False)
        )
    )

    db.commit()

def list_focus_points(db: Session):
    rows = db.query(ExamFocus).all()
    data = []

    for r in rows:
        data.append(
            {
                "id": r.id,
                "skill": r.skill,
                "skill_label": SKILL_LABELS.get(r.skill, r.skill),
                "focus_point": r.focus_point,
                "priority": r.priority,
                "priority_rank": PRIORITY_ORDER.get(r.priority, 9),
                "evidence": json.loads(r.evidence or "{}"),
                "training_method": r.training_method,
                "recommended_days": json.loads(r.recommended_days or "[]"),
            }
        )

    data.sort(key=lambda x: (x["priority_rank"], x["skill"]))
    return data

def group_focus_by_skill(db: Session):
    grouped = {
        "reading": [],
        "writing": [],
        "listening": [],
        "speaking": [],
    }

    for item in list_focus_points(db):
        grouped.setdefault(item["skill"], []).append(item)

    return grouped
