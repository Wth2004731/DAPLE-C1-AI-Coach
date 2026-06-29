import json
from sqlalchemy.orm import Session
from ai_client import ask_qwen_json
from models import Submission
from prompts.listening_coach import build_listening_prompt

def generate_listening_practice(db: Session, transcript: str):
    result = ask_qwen_json(build_listening_prompt(transcript))

    submission = Submission(
        skill="listening",
        prompt="listening transcript practice",
        user_answer=transcript,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None
    )

    db.add(submission)
    db.commit()

    return result
