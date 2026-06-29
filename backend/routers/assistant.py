from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ai_client import ask_qwen_json
from services.pdf_service import extract_uploaded_text, save_upload_file, split_text

router = APIRouter(prefix="/api/assistant", tags=["assistant"])

ASSISTANT_FILE_MAX_CHARS = 160000


def _truncate_text(text: str, max_chars: int = ASSISTANT_FILE_MAX_CHARS) -> str:
    if not text:
        return ""

    if len(text) <= max_chars:
        return text

    return (
        text[:max_chars]
        + "\n\n[CONTENT_TRUNCATED: 文件内容过长，当前只分析了前 "
        + str(max_chars)
        + " 个字符。请提醒用户如需分析后半部分，可以拆分文件或指定页码范围。]"
    )


def build_general_chat_prompt(question: str) -> str:
    template = """
你是一个面向 DAPLE C1 备考、葡萄牙语学习、学术阅读、论文写作和日常资料查询的 AI 资料助手。

用户会直接输入一个问题。你需要根据问题给出清晰、可执行、结构化的回答。

【你可以处理的问题类型】
1. 葡萄牙语语法、词汇、搭配、翻译、改写。
2. DAPLE C1 备考方法、题型解释、学习计划。
3. 学术论文阅读、研究设计、文章思路整理。
4. 文档写作、邮件表达、报告结构建议。
5. 普通资料查询与学习问题。

【回答要求】
1. 用中文解释为主，必要时保留葡萄牙语例句。
2. 如果涉及葡萄牙语表达，必须给出自然、地道、可复用的例句。
3. 如果问题和 DAPLE C1 有关，要说明其考试应用场景。
4. 如果用户要求翻译或改写，要给出修改理由。
5. 当前接口没有文件上下文，只能基于用户问题回答，不要编造不存在的文件内容。
6. 输出必须是 JSON，不要输出 Markdown，不要输出额外说明。

【JSON 输出结构】
{
  "answer_type": "general_chat",
  "answer_cn": "",
  "detailed_explanation_cn": "",
  "key_points": [
    {
      "title": "",
      "explanation_cn": "",
      "evidence": ""
    }
  ],
  "examples": [
    {
      "example": "",
      "explanation_cn": ""
    }
  ],
  "suggestions": [],
  "follow_up_questions": []
}

【用户问题】
__QUESTION__
"""
    return template.replace("__QUESTION__", question or "")


def build_file_analysis_prompt(question: str, filename: str, extracted_text: str) -> str:
    template = """
你是一个可以读取用户上传文件的 AI 资料助手。

用户会上传 PDF / TXT / Markdown 文件，并提出一个具体要求。你必须基于文件内容回答，不能凭空编造文件中不存在的信息。

【你可以完成的任务】
1. 总结文件核心内容。
2. 提取重点、关键词、概念、结构。
3. 按 DAPLE C1 备考角度分析材料。
4. 翻译或解释文件中的指定内容。
5. 根据文件整理复习计划、论文思路、报告框架。
6. 回答用户关于文件内容的具体问题。

【文件依据规则】
1. 如果引用文件内容，必须尽量指出 PAGE / LINE 或 LINE 位置。
2. 如果文件提取文本不完整，要明确说明需要人工核对。
3. 如果用户要求分析某一页，但提取文本中找不到该页，要说明找不到，不要编造。
4. 如果文件过长并被截断，只能基于已提供部分回答。
5. 输出必须是 JSON，不要输出 Markdown，不要输出额外说明。

【JSON 输出结构】
{
  "answer_type": "file_analysis",
  "file_name": "",
  "answer_cn": "",
  "detailed_explanation_cn": "",
  "key_points": [
    {
      "title": "",
      "explanation_cn": "",
      "evidence": ""
    }
  ],
  "file_evidence": [
    {
      "location": "",
      "excerpt": "",
      "explanation_cn": ""
    }
  ],
  "suggestions": [],
  "limitations_cn": [],
  "follow_up_questions": []
}

【上传文件名】
__FILENAME__

【用户要求】
__QUESTION__

【提取出的文件文本，含页码/行号标记】
__EXTRACTED_TEXT__
"""
    return (
        template
        .replace("__FILENAME__", filename or "uploaded_file")
        .replace("__QUESTION__", question or "")
        .replace("__EXTRACTED_TEXT__", extracted_text or "")
    )


@router.post("/chat")
def assistant_chat(payload: dict):
    question = (payload or {}).get("question", "")

    if not question.strip():
        raise HTTPException(status_code=400, detail="请先输入问题")

    return ask_qwen_json(build_general_chat_prompt(question))


@router.post("/file")
def assistant_file(
    file: UploadFile = File(...),
    question: str = Form(...),
):
    if not question.strip():
        raise HTTPException(status_code=400, detail="请先输入你希望 AI 根据文件完成的任务")

    try:
        saved_path = save_upload_file(file, "assistant")
        extracted_text = extract_uploaded_text(saved_path)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"文件读取失败：{exc}") from exc

    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="文件中没有提取到可分析文本，请检查文件是否为扫描版或图片版")

    compact_text = _truncate_text(extracted_text)
    chunks = split_text(compact_text, max_chars=40000)
    prompt_text = "\n\n".join(chunks)

    result = ask_qwen_json(
        build_file_analysis_prompt(
            question=question,
            filename=file.filename,
            extracted_text=prompt_text,
        )
    )

    if isinstance(result, dict):
        result.setdefault("file_name", file.filename)

    return result
