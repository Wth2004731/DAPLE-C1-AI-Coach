import json
from sqlalchemy.orm import Session
from ai_client import ask_qwen_json
from models import Submission, ErrorNote
from prompts.speaking_examiner import build_speaking_prompt

def simulate_speaking(db: Session, topic: str, user_answer: str = ""):
    result = ask_qwen_json(build_speaking_prompt(topic, user_answer))

    submission = Submission(
        skill="speaking",
        prompt=topic,
        user_answer=user_answer or "",
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=result.get("score")
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    for err in result.get("errors_for_notebook", []):
        db.add(
            ErrorNote(
                skill="speaking",
                error_type=err.get("error_type", ""),
                original_text=err.get("original", ""),
                corrected_text=err.get("corrected", ""),
                explanation=err.get("explanation", ""),
                source_submission_id=submission.id,
            )
        )

    db.commit()
    return result
