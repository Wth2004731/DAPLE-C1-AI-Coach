from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import json

from database import get_db
from schemas import ListeningRequest
from ai_client import ask_qwen_json
from models import Submission
from prompts.listening_coach import build_listening_prompt

router = APIRouter(prefix="/api/listening", tags=["listening"])

@router.post("/practice")
def listening_practice(req: ListeningRequest, db: Session = Depends(get_db)):
    result = ask_qwen_json(build_listening_prompt(req.transcript))

    submission = Submission(
        skill="listening",
        prompt="listening transcript practice",
        user_answer=req.transcript,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None
    )

    db.add(submission)
    db.commit()

    return result
