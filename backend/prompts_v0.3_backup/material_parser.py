def build_material_parser_prompt(text: str) -> str:
    return f"""
你是 DAPLE C1 葡萄牙语考试教材分析专家。

请根据下面教材文本，自动拆解教材结构，并输出 JSON。

你需要识别：
1. 教材章节结构
2. 页码范围
3. DAPLE C1 四个考试部分
4. 阅读、写作、听力、口语分别出现在哪些页码
5. 教材中的活动编号
6. 每部分对应的训练技能
7. 每部分对 C1 考试的作用
8. 必学重点
9. 可略读内容

输出 JSON 格式：

{{
  "book_title": "",
  "sections": [
    {{
      "section_title": "",
      "page_start": 0,
      "page_end": 0,
      "exam_part": "",
      "skills": [],
      "activities": [],
      "key_points": [],
      "training_value": "",
      "priority": "high/medium/low"
    }}
  ],
  "exam_parts": {{
    "reading": {{"pages": "", "key_points": []}},
    "writing": {{"pages": "", "key_points": []}},
    "listening": {{"pages": "", "key_points": []}},
    "speaking": {{"pages": "", "key_points": []}}
  }},
  "overall_summary": ""
}}

教材文本：
{text}
"""
