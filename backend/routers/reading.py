from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session
import json

from database import get_db
from schemas import ReadingRequest
from ai_client import ask_qwen_json
from models import Submission, ErrorNote, ExamFocus, DailyPlan, MaterialAnalysis
from prompts.reading_coach import build_reading_analysis_prompt

router = APIRouter(prefix="/api/reading", tags=["reading"])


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


def _get_reading_context(db: Session, day: int | None = None):
    reading_focus_rows = db.query(ExamFocus).filter(
        ExamFocus.skill == "reading"
    ).all()

    reading_focus = [
        {
            "skill": row.skill,
            "focus_point": row.focus_point,
            "priority": row.priority,
            "evidence": _safe_json_loads(row.evidence, row.evidence),
            "training_method": row.training_method,
            "recommended_days": _safe_json_loads(row.recommended_days, []),
        }
        for row in reading_focus_rows
    ]

    plan_query = db.query(DailyPlan)
    if day:
        plan_query = plan_query.filter(DailyPlan.day == day)
    plan_rows = plan_query.order_by(DailyPlan.day.asc()).all()
    plan_days = [_format_plan_day(row) for row in plan_rows]

    # Keep context compact. The prompt only needs the latest merged textbook and sample evidence,
    # not every historical run.
    textbook_analysis = _get_latest_analysis(db, "textbook_merged_analysis")
    sample_analysis = _get_latest_analysis(db, "sample_exam_structure")

    return {
        "reading_focus": reading_focus,
        "plan_days": plan_days,
        "textbook_analysis": textbook_analysis,
        "sample_analysis": sample_analysis,
    }


def build_manual_reading_feedback_prompt(article: str, questions: str, user_answer: str, context_json: str) -> str:
    template = """
你是 DAPLE C1 阅读理解教练。

用户会手动输入阅读文章、题目/选项以及自己的答案或理解。你的任务是直接对用户输入进行阅读讲解和修改意见反馈。

【你必须完成】
1. 分析文章主旨。
2. 分析段落结构。
3. 如果有题目，逐题讲解。
4. 如果有选项，说明每个选项为什么对或错。
5. 对用户答案进行判断：哪里正确、哪里错误、为什么错。
6. 提取 C1 阅读中的关键词、固定搭配、连接词、话语标记和推断点。
7. 给出下次训练建议。
8. 如果系统上下文中有 reading 考试重点或15天计划，请结合它们给出更有针对性的建议。

【准确性规则】
1. 不得编造文章中没有的内容。
2. 如果用户没有提供题目或答案，要明确说明“未提供题目/答案，因此只能分析文章”。
3. 如果无法判断标准答案，只能写“根据文本可推断”，不能说“官方答案是”。
4. 输出必须是 JSON，不要输出 Markdown，不要输出额外说明。

【JSON 输出结构】
{
  "mode": "manual_reading_feedback",
  "article_summary_cn": "",
  "paragraph_structure": [
    {
      "paragraph": "",
      "main_idea_cn": "",
      "function_cn": ""
    }
  ],
  "question_analysis": [
    {
      "question_number": "",
      "question_or_prompt": "",
      "tested_skill": "",
      "user_answer": "",
      "answer_judgement_cn": "",
      "correct_answer_or_inference": "",
      "textual_evidence": "",
      "option_analysis": [
        {
          "option": "",
          "judgement_cn": "",
          "reason_cn": ""
        }
      ],
      "why_user_may_be_wrong_cn": "",
      "how_to_fix_cn": ""
    }
  ],
  "c1_language_points": [
    {
      "item": "",
      "type": "vocabulary/collocation/connector/discourse_marker/inference/register/grammar",
      "meaning_cn": "",
      "why_important_for_c1_cn": "",
      "example_from_article": ""
    }
  ],
  "reading_strategy_feedback": {
    "main_problem_cn": "",
    "what_to_keep_cn": "",
    "what_to_improve_cn": "",
    "next_training_suggestion_cn": ""
  },
  "connection_to_daily_plan": {
    "related_reading_focus": [],
    "related_plan_days": [],
    "how_this_practice_supports_plan_cn": ""
  }
}

【系统上下文：reading 考试重点 / 15天计划 / 教材与样卷分析】
__CONTEXT_JSON__

【用户输入：阅读文章】
__ARTICLE__

【用户输入：题目 / 选项】
__QUESTIONS__

【用户输入：我的答案 / 我的理解】
__USER_ANSWER__
"""
    return (
        template
        .replace("__CONTEXT_JSON__", context_json)
        .replace("__ARTICLE__", article or "")
        .replace("__QUESTIONS__", questions or "")
        .replace("__USER_ANSWER__", user_answer or "")
    )


def build_daily_reading_training_prompt(day: int | None, context_json: str) -> str:
    template = """
你是 DAPLE C1 今日阅读训练设计教练。

你的任务是根据系统已经生成的考试重点、15天计划、教材分析和样卷分析，为用户生成“今日阅读训练内容”。这不是批改用户输入，而是主动给用户安排今天应该练什么。

【你必须完成】
1. 自动读取 reading 考试重点。
2. 自动读取15天计划中与 reading 相关的任务；如果指定 day，只关注该 day。
3. 自动读取教材分析中 reading 相关页码、活动和人工核对项。
4. 自动读取样卷分析中 reading 题型、风险点和逐题分析；如果样卷没有 reading，必须说明。
5. 生成今日阅读训练建议。
6. 如果教材或样卷证据不足，要生成 AI 扩展阅读练习，并明确 source_type="ai_generated_extension"。
7. 输出一篇 C1 水平阅读训练文章、3–5 道题、答案推断和详细讲解。

【准确性规则】
1. 不得编造教材页码、Atividade 编号或样卷题号。
2. 如果使用教材页码或活动编号，但证据不完整，manual_check_required 必须为 true。
3. AI 生成的阅读文章和题目必须标记为 ai_generated_extension。
4. 输出必须是 JSON，不要输出 Markdown，不要输出额外说明。

【JSON 输出结构】
{
  "mode": "daily_reading_training",
  "target_day": null,
  "today_reading_focus": {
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
  "ai_generated_reading_practice": {
    "source_type": "ai_generated_extension",
    "article_title": "",
    "article_level": "C1",
    "article_text": "",
    "questions": [
      {
        "question_number": "",
        "question_type": "main_idea/detail/inference/connector/vocabulary/attitude/tone",
        "question": "",
        "options": [],
        "answer_or_inference": "",
        "explanation_cn": "",
        "tested_skill": ""
      }
    ],
    "c1_language_points": [
      {
        "item": "",
        "type": "vocabulary/collocation/connector/discourse_marker/inference/register/grammar",
        "meaning_cn": "",
        "example": ""
      }
    ]
  },
  "today_output_task": "",
  "self_checklist": [],
  "next_step_suggestion_cn": ""
}

【系统上下文：reading 考试重点 / 15天计划 / 教材与样卷分析】
__CONTEXT_JSON__

【用户指定 day】
__DAY__
"""
    return (
        template
        .replace("__CONTEXT_JSON__", context_json)
        .replace("__DAY__", str(day) if day else "未指定")
    )


@router.post("/analyze")
def analyze_reading(req: ReadingRequest, db: Session = Depends(get_db)):
    """
    Backward-compatible endpoint used by the old ReadingCoach page.
    It analyzes the manually pasted article and optional questions.
    """
    result = ask_qwen_json(build_reading_analysis_prompt(req.article, req.questions or ""))

    submission = Submission(
        skill="reading",
        prompt=req.questions or "reading analysis",
        user_answer=req.article,
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None
    )
    db.add(submission)
    db.commit()

    return result


@router.post("/analyze-manual")
def analyze_manual_reading(payload: dict = Body(...), db: Session = Depends(get_db)):
    """
    Part 1: user manually inputs an article, questions/options, and their answer.
    AI gives direct reading feedback and correction suggestions.
    """
    article = payload.get("article", "")
    questions = payload.get("questions", "")
    user_answer = payload.get("user_answer", "")
    day = payload.get("day")

    if not article.strip():
        raise HTTPException(status_code=400, detail="请先输入阅读文章")

    context = _get_reading_context(db, day=day if isinstance(day, int) else None)
    context_json = json.dumps(context, ensure_ascii=False)

    result = ask_qwen_json(
        build_manual_reading_feedback_prompt(
            article=article,
            questions=questions,
            user_answer=user_answer,
            context_json=context_json,
        )
    )

    submission = Submission(
        skill="reading",
        prompt=questions or "manual reading feedback",
        user_answer=json.dumps({
            "article": article,
            "questions": questions,
            "user_answer": user_answer,
        }, ensure_ascii=False),
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None,
    )
    db.add(submission)
    db.commit()

    return result


@router.post("/daily-training")
def generate_daily_reading_training(payload: dict = Body(default={}), db: Session = Depends(get_db)):
    """
    Part 2: system generates today's reading training based on exam focus,
    the 15-day plan, textbook analysis, and sample-exam analysis.
    """
    day = payload.get("day") if payload else None
    if day is not None:
        try:
            day = int(day)
        except Exception:
            raise HTTPException(status_code=400, detail="day 必须是数字")

    context = _get_reading_context(db, day=day)
    context_json = json.dumps(context, ensure_ascii=False)

    if not context.get("reading_focus") and not context.get("plan_days"):
        raise HTTPException(status_code=400, detail="请先生成考试重点和15天计划，再生成今日阅读训练")

    result = ask_qwen_json(
        build_daily_reading_training_prompt(day=day, context_json=context_json)
    )

    submission = Submission(
        skill="reading",
        prompt=f"daily reading training day {day or 'auto'}",
        user_answer="",
        ai_feedback=json.dumps(result, ensure_ascii=False),
        score=None,
    )
    db.add(submission)
    db.commit()

    return result
