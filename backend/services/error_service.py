from collections import defaultdict
from sqlalchemy.orm import Session
from models import ErrorNote

def list_errors(db: Session):
    rows = db.query(ErrorNote).order_by(ErrorNote.id.desc()).all()
    return [format_error(row) for row in rows]

def format_error(row: ErrorNote):
    return {
        "id": row.id,
        "skill": row.skill,
        "error_type": row.error_type,
        "original_text": row.original_text,
        "corrected_text": row.corrected_text,
        "explanation": row.explanation,
        "mastered": row.mastered,
        "review_count": row.review_count,
        "created_at": row.created_at,
    }

def group_errors(db: Session):
    grouped = defaultdict(list)
    for item in list_errors(db):
        grouped[item["skill"]].append(item)
    return dict(grouped)

def get_error_stats(db: Session):
    rows = db.query(ErrorNote).all()
    stats = {
        "total": len(rows),
        "mastered": 0,
        "unmastered": 0,
        "by_skill": defaultdict(int),
        "by_type": defaultdict(int),
    }

    for row in rows:
        if row.mastered:
            stats["mastered"] += 1
        else:
            stats["unmastered"] += 1

        stats["by_skill"][row.skill] += 1
        stats["by_type"][row.error_type or "unknown"] += 1

    stats["by_skill"] = dict(stats["by_skill"])
    stats["by_type"] = dict(stats["by_type"])
    return stats
