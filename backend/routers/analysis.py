from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json

from database import get_db
from models import MaterialFile, MaterialAnalysis, ExamFocus, DailyPlan
from ai_client import ask_qwen_json
from prompts.material_parser import build_material_parser_prompt
from prompts.sample_exam_analyzer import build_sample_exam_analyzer_prompt
from prompts.focus_builder import build_focus_builder_prompt
from prompts.plan_generator import build_plan_generator_prompt
from services.plan_service import save_daily_plan, list_plan


router = APIRouter(prefix="/api/analysis", tags=["analysis"])

TEXTBOOK_PART_ANALYSIS_MAX_CHARS = 120000
SAMPLE_EXAM_ANALYSIS_MAX_CHARS = 120000
MERGE_TEXTBOOK_ANALYSIS_MAX_CHARS = 300000


def prepare_analysis_text(raw_text: str, max_chars: int) -> str:
    """
    Keep page/line markers while sending enough extracted PDF text to the AI.

    Long textbooks should be analyzed by parts. Each part keeps its page/line
    markers, then all part-level analyses are merged into one textbook-level
    analysis before exam focus and the 15-day plan are regenerated.
    """
    text = raw_text or ""
    if len(text) <= max_chars:
        return text

    return text[:max_chars]


def clear_downstream_analysis(db: Session):
    """
    Clear stale exam focus and 15-day plans after textbook/sample-exam analysis.

    Exam focus and daily plans are derived from the latest textbook and sample
    exam analyses. Once either source analysis changes, previously generated
    focus points and plans are no longer reliable and must be regenerated.
    """
    db.query(ExamFocus).delete()
    db.query(DailyPlan).delete()


def save_analysis_record(db: Session, file_id: int | None, analysis_type: str, result: dict):
    record = MaterialAnalysis(
        file_id=file_id,
        analysis_type=analysis_type,
        result_json=json.dumps(result, ensure_ascii=False)
    )
    db.add(record)
    return record


def build_textbook_merge_prompt(part_analyses_json: str) -> str:
    template = """
你是 DAPLE C1 葡萄牙语备考教材总分析导师。

现在你收到的是同一本 DAPLE C1 教材被拆分成多个 PDF 分卷后的【分卷分析结果】。你的任务不是重新猜测 PDF 原文，而是把这些分卷分析结果合并成一份“整本教材总分析”。

【核心目标】
1. 合并所有分卷中的章节、页码、活动、附录、答案、音频转写、样卷相关信息。
2. 形成完整教材结构图。
3. 整理 DAPLE C1 reading / writing / listening / speaking / grammar_vocabulary 的训练地图。
4. 标出哪些页和活动适合 15 天冲刺使用。
5. 标出哪些内容仍然需要人工核对。
6. 该结果会被后续“考试重点”和“15天计划”使用，所以必须具体、可执行、可追溯。

【最高优先级规则】
1. 只能基于输入的分卷分析结果合并。
2. 不得编造分卷分析中不存在的页码、章节、Atividade、Audio、答案页或考试时间。
3. 如果某个活动只有编号和页码，没有题干内容，必须标记 manual_check_required=true。
4. 如果不同分卷分析之间有冲突，必须放入 manual_check_items。
5. 输出只能是 JSON，不要输出 Markdown，不要输出解释性文字。

【合并质量要求：不能压缩成概要】
1. 必须保留六个分卷中的主要信息，不能只选前几个重点。
2. chapter_analysis 要覆盖所有分卷识别到的章节。
3. page_range_map 要覆盖整本教材的主要页段；如果有 6 个分卷，至少输出 18 个页段，最好 24–36 个页段。
4. activity_analysis 要尽量合并所有分卷中的活动；如果分卷中出现 Activity/Atividade 编号，即使题干缺失，也必须保留并标记 manual_check_required=true。
5. skill_focus_map 必须分别整理 reading、writing、listening、speaking、grammar_vocabulary，每个技能都要列出相关页码和活动。
6. must_review_before_exam 至少输出 10 项考前必复习内容。
7. fifteen_day_textbook_strategy 必须把整本教材分配到 15 天，而不是只给 3–5 个笼统阶段。
8. manual_check_items 必须汇总所有活动题干缺失、答案页、音频编号、转写、图片/表格/OCR 不确定项目。
9. 输出要具体到页码、活动编号、能力、使用方法。不要写“复习相关章节”这种空话。

【JSON 输出结构】
{
  "material_name": "",
  "analysis_type": "textbook_merged_analysis",
  "merged_scope": {
    "parts_merged": 0,
    "page_range_covered": "",
    "chapters_covered": [],
    "activity_ranges_covered": [],
    "appendices_detected": [],
    "manual_check_required": true
  },
  "overall_summary": {
    "what_this_book_is_for_cn": "",
    "how_it_supports_daple_c1_cn": "",
    "best_use_in_15_days_cn": "",
    "must_use_parts": [],
    "optional_parts": [],
    "parts_requiring_manual_check": []
  },
  "chapter_analysis": [
    {
      "chapter_number": "",
      "chapter_title": "",
      "page_range": "",
      "main_purpose_cn": "",
      "main_content_cn": "",
      "daple_skills_targeted": [],
      "exam_parts_supported": [],
      "why_important_for_c1_cn": "",
      "how_to_study_this_chapter_cn": "",
      "priority": "very_high/high/medium/low",
      "source_evidence": "",
      "manual_check_required": false
    }
  ],
  "page_range_map": [
    {
      "pages": "",
      "section_or_topic": "",
      "content_type": "theory/activity/answer_key/audio_transcript/exam_model/grammar/vocabulary/strategy/mixed",
      "main_content_cn": "",
      "related_activities": [],
      "daple_skill": "",
      "exam_part": "",
      "recommended_use_cn": "",
      "priority": "high/medium/low",
      "source_evidence": "",
      "manual_check_required": false
    }
  ],
  "activity_analysis": [
    {
      "activity_id": "",
      "page_or_page_range": "",
      "activity_type": "reading/writing/listening/speaking/grammar/vocabulary/exam_strategy/unknown",
      "activity_title_or_prompt": "",
      "what_it_trains_cn": "",
      "daple_exam_part": "",
      "why_it_matters_for_c1_cn": "",
      "how_to_do_it_cn": "",
      "expected_output_cn": "",
      "suggested_review_method_cn": "",
      "priority": "very_high/high/medium/low",
      "source_evidence": "",
      "manual_check_required": true
    }
  ],
  "skill_focus_map": {
    "reading": {
      "related_pages": [],
      "related_activities": [],
      "what_to_train_cn": "",
      "how_to_train_in_15_days_cn": "",
      "manual_check_required": true
    },
    "writing": {
      "related_pages": [],
      "related_activities": [],
      "what_to_train_cn": "",
      "how_to_train_in_15_days_cn": "",
      "manual_check_required": true
    },
    "listening": {
      "related_pages": [],
      "related_activities": [],
      "what_to_train_cn": "",
      "how_to_train_in_15_days_cn": "",
      "manual_check_required": true
    },
    "speaking": {
      "related_pages": [],
      "related_activities": [],
      "what_to_train_cn": "",
      "how_to_train_in_15_days_cn": "",
      "manual_check_required": true
    },
    "grammar_vocabulary": {
      "related_pages": [],
      "related_activities": [],
      "what_to_train_cn": "",
      "how_to_train_in_15_days_cn": "",
      "manual_check_required": true
    }
  },
  "fifteen_day_textbook_strategy": [
    {
      "day_range": "",
      "study_focus": "",
      "pages_to_use": "",
      "activities_to_use": [],
      "what_to_do_cn": "",
      "expected_output_cn": "",
      "manual_check_required": true
    }
  ],
  "must_review_before_exam": [
    {
      "item": "",
      "pages": "",
      "reason_cn": "",
      "how_to_review_cn": "",
      "priority": "high"
    }
  ],
  "manual_check_items": [
    {
      "item": "",
      "reason": "",
      "suggested_manual_check": "",
      "source_evidence": ""
    }
  ]
}

【分卷分析结果】
__PART_ANALYSES_JSON__
"""
    return template.replace("__PART_ANALYSES_JSON__", part_analyses_json)


@router.post("/textbook/{file_id}")
def analyze_textbook(file_id: int, db: Session = Depends(get_db)):
    """
    Backward-compatible endpoint.

    In the current workflow, textbook PDFs should be split into parts and each
    uploaded part is analyzed as textbook_part_analysis. After all parts are
    analyzed, call /merge-textbook to create textbook_merged_analysis.
    """
    return analyze_textbook_part(file_id=file_id, db=db)


@router.post("/textbook-part/{file_id}")
def analyze_textbook_part(file_id: int, db: Session = Depends(get_db)):
    file = db.query(MaterialFile).filter(MaterialFile.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="file not found")

    text = prepare_analysis_text(file.extracted_text or "", TEXTBOOK_PART_ANALYSIS_MAX_CHARS)
    result = ask_qwen_json(build_material_parser_prompt(text))

    result["analysis_type"] = "textbook_part_analysis"
    result["source_file_id"] = file_id

    save_analysis_record(
        db=db,
        file_id=file_id,
        analysis_type="textbook_part_analysis",
        result=result
    )
    clear_downstream_analysis(db)
    db.commit()

    return {
        **result,
        "regeneration_required": True,
        "regeneration_message": "教材分卷分析已更新。整本教材总分析、考试重点和15天计划需要重新生成。"
    }


@router.post("/merge-textbook")
def merge_textbook_parts(db: Session = Depends(get_db)):
    part_rows = db.query(MaterialAnalysis).filter(
        MaterialAnalysis.analysis_type == "textbook_part_analysis"
    ).order_by(MaterialAnalysis.id.asc()).all()

    if not part_rows:
        raise HTTPException(status_code=400, detail="请先逐一分析教材分卷")

    part_payload = []
    for row in part_rows:
        part_payload.append({
            "analysis_id": row.id,
            "file_id": row.file_id,
            "result": json.loads(row.result_json)
        })

    part_json = json.dumps(part_payload, ensure_ascii=False)
    part_json = prepare_analysis_text(part_json, MERGE_TEXTBOOK_ANALYSIS_MAX_CHARS)

    result = ask_qwen_json(build_textbook_merge_prompt(part_json))
    result["analysis_type"] = "textbook_merged_analysis"
    result["parts_merged"] = len(part_rows)

    save_analysis_record(
        db=db,
        file_id=None,
        analysis_type="textbook_merged_analysis",
        result=result
    )
    clear_downstream_analysis(db)
    db.commit()

    return {
        **result,
        "regeneration_required": True,
        "regeneration_message": "整本教材总分析已生成。请重新生成考试重点和15天计划。"
    }


@router.post("/sample-exam/{file_id}")
def analyze_sample_exam(file_id: int, db: Session = Depends(get_db)):
    file = db.query(MaterialFile).filter(MaterialFile.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="file not found")

    text = prepare_analysis_text(file.extracted_text or "", SAMPLE_EXAM_ANALYSIS_MAX_CHARS)
    result = ask_qwen_json(build_sample_exam_analyzer_prompt(text))

    save_analysis_record(
        db=db,
        file_id=file_id,
        analysis_type="sample_exam_structure",
        result=result
    )
    clear_downstream_analysis(db)
    db.commit()

    return {
        **result,
        "regeneration_required": True,
        "regeneration_message": "样卷分析已更新。考试重点和15天计划已清空，请重新生成考试重点和15天计划。"
    }


@router.post("/build-focus")
def build_focus(db: Session = Depends(get_db)):
    textbook = db.query(MaterialAnalysis).filter(
        MaterialAnalysis.analysis_type == "textbook_merged_analysis"
    ).order_by(MaterialAnalysis.id.desc()).first()

    if not textbook:
        textbook = db.query(MaterialAnalysis).filter(
            MaterialAnalysis.analysis_type == "textbook_part_analysis"
        ).order_by(MaterialAnalysis.id.desc()).first()

    if not textbook:
        textbook = db.query(MaterialAnalysis).filter(
            MaterialAnalysis.analysis_type == "textbook_structure"
        ).order_by(MaterialAnalysis.id.desc()).first()

    sample = db.query(MaterialAnalysis).filter(
        MaterialAnalysis.analysis_type == "sample_exam_structure"
    ).order_by(MaterialAnalysis.id.desc()).first()

    if not textbook or not sample:
        raise HTTPException(status_code=400, detail="请先完成教材分析和样卷分析")

    result = ask_qwen_json(
        build_focus_builder_prompt(textbook.result_json, sample.result_json)
    )

    db.query(ExamFocus).delete()

    for item in result.get("focus_points", []):
        db.add(ExamFocus(
            skill=item.get("skill", ""),
            focus_point=item.get("focus_point", ""),
            priority=item.get("priority", "medium"),
            evidence=json.dumps({
                "textbook": item.get("evidence_from_textbook", ""),
                "sample_exam": item.get("evidence_from_sample_exam", "")
            }, ensure_ascii=False),
            training_method=item.get("training_method", ""),
            recommended_days=json.dumps(item.get("recommended_days", []), ensure_ascii=False)
        ))

    save_analysis_record(
        db=db,
        file_id=None,
        analysis_type="exam_focus",
        result=result
    )
    db.commit()

    return result


@router.post("/generate-plan")
def generate_plan(db: Session = Depends(get_db)):
    focuses = db.query(ExamFocus).all()
    if not focuses:
        raise HTTPException(status_code=400, detail="请先生成考试重点")

    focus_json = [
        {
            "skill": f.skill,
            "focus_point": f.focus_point,
            "priority": f.priority,
            "evidence": f.evidence,
            "training_method": f.training_method,
            "recommended_days": f.recommended_days
        }
        for f in focuses
    ]

    # Use the same guarded saving path as /api/plan/.
    # This prevents /api/analysis/generate-plan from returning or storing
    # unguarded Activity/page/audio/timing claims.
    result = ask_qwen_json(build_plan_generator_prompt(json.dumps(focus_json, ensure_ascii=False)))
    save_daily_plan(db, result)

    # Return the guarded version immediately, so the frontend preview and
    # /api/plan/ stay consistent.
    return {"days": list_plan(db)}


@router.get("/focus")
def get_focus(db: Session = Depends(get_db)):
    focuses = db.query(ExamFocus).all()
    return [
        {
            "id": f.id,
            "skill": f.skill,
            "focus_point": f.focus_point,
            "priority": f.priority,
            "evidence": f.evidence,
            "training_method": f.training_method,
            "recommended_days": f.recommended_days
        }
        for f in focuses
    ]


@router.get("/history")
def get_analysis_history(db: Session = Depends(get_db)):
    rows = db.query(MaterialAnalysis).order_by(MaterialAnalysis.id.desc()).all()
    return [
        {
            "id": r.id,
            "file_id": r.file_id,
            "analysis_type": r.analysis_type,
            "created_at": r.created_at,
            "result_json": json.loads(r.result_json)
        }
        for r in rows
    ]
