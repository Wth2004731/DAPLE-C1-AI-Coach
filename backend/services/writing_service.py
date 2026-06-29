import json
from sqlalchemy.orm import Session
from ai_client import ask_qwen_json
from models import Submission, ErrorNote
from prompts.writing_examiner import build_writing_feedback_prompt

def evaluate_writing(db: Session, day: int | None, task: str, user_text: str):
    result = ask_qwen_json(build_writing_feedback_prompt(task, user_text))

    submission = Submission(
        day=day,
        skill="writing",
        prompt=task,
        user_answer=user_text,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=result.get("overall_score")
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    for err in result.get("errors_for_notebook", []):
        db.add(
            ErrorNote(
                skill="writing",
                error_type=err.get("error_type", ""),
                original_text=err.get("original", ""),
                corrected_text=err.get("corrected", ""),
                explanation=err.get("explanation", ""),
                source_submission_id=submission.id,
            )
        )

    db.commit()
    return result
