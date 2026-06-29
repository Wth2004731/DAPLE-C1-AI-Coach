import json
from sqlalchemy.orm import Session
from ai_client import ask_qwen_json
from models import Submission
from prompts.reading_coach import build_reading_analysis_prompt

def analyze_reading_text(db: Session, article: str, questions: str = ""):
    result = ask_qwen_json(build_reading_analysis_prompt(article, questions or ""))

    submission = Submission(
        skill="reading",
        prompt=questions or "reading analysis",
        user_answer=article,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None
    )

    db.add(submission)
    db.commit()

    return result
