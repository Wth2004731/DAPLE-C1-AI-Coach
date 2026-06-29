from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session
import json

from database import get_db
from schemas import WritingRequest
from ai_client import ask_qwen_json
from models import Submission, ExamFocus, DailyPlan, MaterialAnalysis
from prompts.writing_examiner import build_writing_feedback_prompt

router = APIRouter(prefix="/api/writing", tags=["writing"])


def _safe_json_loads(value, fallback):
    if not value:
        return fallback
    try:
        return json.loads(value)
    except Exception:
        return fallback


def _format_plan_day(row: DailyPlan):
    return {
        "day": row.day,
        "title": row.title,
        "pages": row.pages,
        "exam_part": row.exam_part,
        "goal": row.goal,
        "tasks": _safe_json_loads(row.tasks_json, []),
        "ai_tasks": _safe_json_loads(row.ai_tasks_json, []),
        "checklist": _safe_json_loads(row.checklist_json, []),
        "output_requirement": row.output_requirement,
        "estimated_time_minutes": row.estimated_time_minutes,
    }


def _get_latest_analysis(db: Session, analysis_type: str):
    row = db.query(MaterialAnalysis).filter(
        MaterialAnalysis.analysis_type == analysis_type
    ).order_by(MaterialAnalysis.id.desc()).first()

    if not row:
        return None

    return _safe_json_loads(row.result_json, None)


def _get_writing_context(db: Session, day: int | None = None):
    writing_focus_rows = db.query(ExamFocus).filter(
        ExamFocus.skill == "writing"
    ).all()

    writing_focus = [
        {
            "skill": row.skill,
            "focus_point": row.focus_point,
            "priority": row.priority,
            "evidence": _safe_json_loads(row.evidence, row.evidence),
            "training_method": row.training_method,
            "recommended_days": _safe_json_loads(row.recommended_days, []),
        }
        for row in writing_focus_rows
    ]

    plan_query = db.query(DailyPlan)
    if day:
        plan_query = plan_query.filter(DailyPlan.day == day)
    plan_rows = plan_query.order_by(DailyPlan.day.asc()).all()
    plan_days = [_format_plan_day(row) for row in plan_rows]

    textbook_analysis = _get_latest_analysis(db, "textbook_merged_analysis")
    sample_analysis = _get_latest_analysis(db, "sample_exam_structure")

    return {
        "writing_focus": writing_focus,
        "plan_days": plan_days,
        "textbook_analysis": textbook_analysis,
        "sample_analysis": sample_analysis,
    }


def build_manual_writing_feedback_prompt(task: str, user_text: str, writing_type: str, context_json: str) -> str:
    template = """
你是 DAPLE C1 写作批改导师。

用户会手动输入写作题目和自己的葡语作文。你的任务是直接批改用户作文，并结合系统中的 writing 考试重点、15天计划、教材分析和样卷分析给出针对性修改意见。

【你必须完成】
1. 判断作文是否回应题目。
2. 判断写作类型：formal letter / argumentative essay / narrative essay / sentence rewriting / other。
3. 从 C1 写作角度分析结构、逻辑、语法、词汇、语域、连接词、准确性。
4. 给出逐句或局部修改建议。
5. 给出 C1 级别提升表达。
6. 给出修改后版本。
7. 给出下次写作训练建议。
8. 如果系统上下文中有 writing 考试重点或15天计划，请说明这篇作文和当前备考计划的关系。

【准确性规则】
1. 不要编造官方分数。
2. 可以给“非官方水平估计”，但必须说明不是官方评分。
3. 不得编造题目中没有的要求。
4. 如果用户作文为空，必须提示无法批改。
5. 输出必须是 JSON，不要输出 Markdown，不要输出额外说明。

【JSON 输出结构】
{
  "mode": "manual_writing_feedback",
  "detected_writing_type": "",
  "task_understanding_cn": "",
  "overall_feedback": {
    "estimated_level_non_official": "",
    "main_strengths_cn": [],
    "main_problems_cn": [],
    "top_priority_to_fix_cn": ""
  },
  "rubric_feedback": {
    "task_completion": {
      "judgement_cn": "",
      "problems_cn": [],
      "how_to_improve_cn": ""
    },
    "organization_coherence": {
      "judgement_cn": "",
      "problems_cn": [],
      "how_to_improve_cn": ""
    },
    "grammar_accuracy": {
      "judgement_cn": "",
      "problems_cn": [],
      "how_to_improve_cn": ""
    },
    "lexical_range_and_precision": {
      "judgement_cn": "",
      "problems_cn": [],
      "how_to_improve_cn": ""
    },
    "register_and_style": {
      "judgement_cn": "",
      "problems_cn": [],
      "how_to_improve_cn": ""
    }
  },
  "sentence_level_corrections": [
    {
      "original": "",
      "problem_type": "grammar/vocabulary/register/coherence/task_response/spelling/punctuation",
      "problem_cn": "",
      "improved_version": "",
      "explanation_cn": ""
    }
  ],
  "c1_upgrade_expressions": [
    {
      "original_or_simple_expression": "",
      "c1_expression": "",
      "usage_note_cn": ""
    }
  ],
  "rewritten_version": {
    "note_cn": "这是基于用户原文的改写版本，不代表官方范文。",
    "text": ""
  },
  "next_writing_training_plan": {
    "what_to_practice_next_cn": "",
    "specific_exercise_cn": "",
    "connection_to_daple_c1_cn": ""
  },
  "connection_to_daily_plan": {
    "related_writing_focus": [],
    "related_plan_days": [],
    "how_this_practice_supports_plan_cn": ""
  }
}

【系统上下文：writing 考试重点 / 15天计划 / 教材与样卷分析】
__CONTEXT_JSON__

【用户指定写作类型】
__WRITING_TYPE__

【用户输入：写作题目】
__TASK__

【用户输入：作文】
__USER_TEXT__
"""
    return (
        template
        .replace("__CONTEXT_JSON__", context_json)
        .replace("__WRITING_TYPE__", writing_type or "未指定")
        .replace("__TASK__", task or "")
        .replace("__USER_TEXT__", user_text or "")
    )


def build_daily_writing_training_prompt(day: int | None, writing_type: str, context_json: str) -> str:
    template = """
你是 DAPLE C1 今日写作训练设计教练。

你的任务是根据系统已经生成的考试重点、15天计划、教材分析和样卷分析，为用户生成“今日写作训练内容”。这不是批改用户作文，而是主动给用户安排今天应该写什么、怎么写、怎么检查。

【你必须完成】
1. 自动读取 writing 考试重点。
2. 自动读取15天计划中与 writing 相关的任务；如果指定 day，只关注该 day。
3. 自动读取样卷分析中的写作题型、题号、风险点、句型转换题、formal letter、essay 等信息。
4. 自动读取教材分析中 writing 相关页码、活动和人工核对项。
5. 生成今日写作训练建议。
6. 给出一个 DAPLE C1 风格写作题目。
7. 给出写作结构框架。
8. 给出可直接使用的 C1 表达。
9. 给出自查清单。
10. 如有必要，给出一篇参考范文，但必须标注为 AI 生成参考，不是官方范文。

【准确性规则】
1. 不得编造教材页码、Atividade 编号或样卷题号。
2. 如果使用教材页码或活动编号，但证据不完整，manual_check_required 必须为 true。
3. AI 生成的写作题目和范文必须标记为 ai_generated_extension。
4. 不得说“官方范文”或“官方标准答案”，除非上传材料明确提供。
5. 输出必须是 JSON，不要输出 Markdown，不要输出额外说明。

【JSON 输出结构】
{
  "mode": "daily_writing_training",
  "target_day": null,
  "today_writing_focus": {
    "focus_title": "",
    "why_today_cn": "",
    "source_type": "combined_inference",
    "source_evidence": "",
    "manual_check_required": false
  },
  "recommended_textbook_or_sample_tasks": [
    {
      "task": "",
      "pages_or_location": "",
      "how_to_use_cn": "",
      "source_type": "textbook_based/sample_exam_based/combined_inference/uncertain",
      "source_evidence": "",
      "manual_check_required": true
    }
  ],
  "ai_generated_writing_task": {
    "source_type": "ai_generated_extension",
    "writing_type": "formal_letter/argumentative_essay/narrative_essay/sentence_rewriting/other",
    "task_prompt": "",
    "word_limit_or_length_guidance": "",
    "requirements_cn": [],
    "suggested_structure": [
      {
        "part": "",
        "function_cn": "",
        "useful_expressions": []
      }
    ],
    "c1_expressions": [
      {
        "expression": "",
        "meaning_cn": "",
        "usage_note_cn": ""
      }
    ],
    "self_checklist": [],
    "reference_answer": {
      "note_cn": "AI 生成参考，不是官方范文。",
      "text": ""
    }
  },
  "today_output_task": "",
  "next_step_suggestion_cn": ""
}

【系统上下文：writing 考试重点 / 15天计划 / 教材与样卷分析】
__CONTEXT_JSON__

【用户指定 day】
__DAY__

【用户指定写作类型】
__WRITING_TYPE__
"""
    return (
        template
        .replace("__CONTEXT_JSON__", context_json)
        .replace("__DAY__", str(day) if day else "未指定")
        .replace("__WRITING_TYPE__", writing_type or "未指定")
    )


@router.post("/feedback")
def writing_feedback(req: WritingRequest, db: Session = Depends(get_db)):
    """
    Backward-compatible endpoint used by the old WritingCoach page.
    """
    result = ask_qwen_json(build_writing_feedback_prompt(req.task, req.user_text))

    submission = Submission(
        skill="writing",
        prompt=req.task,
        user_answer=req.user_text,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=result.get("estimated_score")
    )
    db.add(submission)

    for e in result.get("errors", []):
        db.add(ErrorNote(
            skill="writing",
            original_text=e.get("original", ""),
            corrected_text=e.get("corrected", ""),
            explanation=e.get("explanation", ""),
            source_submission_id=None
        ))

    db.commit()

    return result


@router.post("/analyze-manual")
def analyze_manual_writing(payload: dict = Body(...), db: Session = Depends(get_db)):
    """
    Part 1: user manually inputs task and essay. AI gives direct writing feedback.
    """
    task = payload.get("task", "")
    user_text = payload.get("user_text", "")
    writing_type = payload.get("writing_type", "")
    day = payload.get("day")

    if not user_text.strip():
        raise HTTPException(status_code=400, detail="请先输入你的作文")

    if day is not None:
        try:
            day = int(day)
        except Exception:
            day = None

    context = _get_writing_context(db, day=day)
    context_json = json.dumps(context, ensure_ascii=False)

    result = ask_qwen_json(
        build_manual_writing_feedback_prompt(
            task=task,
            user_text=user_text,
            writing_type=writing_type,
            context_json=context_json,
        )
    )

    submission = Submission(
        skill="writing",
        prompt=task or "manual writing feedback",
        user_answer=user_text,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None,
    )
    db.add(submission)
    db.commit()

    return result


@router.post("/daily-training")
def generate_daily_writing_training(payload: dict = Body(default={}), db: Session = Depends(get_db)):
    """
    Part 2: system generates today's writing training based on exam focus,
    the 15-day plan, textbook analysis, and sample-exam analysis.
    """
    day = payload.get("day") if payload else None
    writing_type = payload.get("writing_type", "") if payload else ""

    if day is not None:
        try:
            day = int(day)
        except Exception:
            raise HTTPException(status_code=400, detail="day 必须是数字")

    context = _get_writing_context(db, day=day)
    context_json = json.dumps(context, ensure_ascii=False)

    if not context.get("writing_focus") and not context.get("plan_days"):
        raise HTTPException(status_code=400, detail="请先生成考试重点和15天计划，再生成今日写作训练")

    result = ask_qwen_json(
        build_daily_writing_training_prompt(
            day=day,
            writing_type=writing_type,
            context_json=context_json,
        )
    )

    submission = Submission(
        skill="writing",
        prompt=f"daily writing training day {day or 'auto'}",
        user_answer="",
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None,
    )
    db.add(submission)
    db.commit()

    return result
