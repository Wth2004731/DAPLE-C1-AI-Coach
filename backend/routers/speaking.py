from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import json

from database import get_db
from schemas import SpeakingRequest
from ai_client import ask_qwen_json
from models import Submission, ErrorNote
from prompts.speaking_examiner import build_speaking_prompt

router = APIRouter(prefix="/api/speaking", tags=["speaking"])

@router.post("/simulate")
def speaking_simulate(req: SpeakingRequest, db: Session = Depends(get_db)):
    result = ask_qwen_json(build_speaking_prompt(req.topic, req.user_answer or ""))

    submission = Submission(
        skill="speaking",
        prompt=req.topic,
        user_answer=req.user_answer or "",
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=result.get("score")
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    for err in result.get("errors_for_notebook", []):
        db.add(ErrorNote(
            skill="speaking",
            error_type=err.get("error_type", ""),
            original_text=err.get("original", ""),
            corrected_text=err.get("corrected", ""),
            explanation=err.get("explanation", ""),
            source_submission_id=submission.id
        ))

    db.commit()
    return result
