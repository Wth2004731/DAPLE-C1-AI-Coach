def build_sample_exam_analyzer_prompt(text: str) -> str:
    return f"""
你是 DAPLE C1 真题样卷分析专家。

请分析下面的真题样卷或官方样题文本，输出 JSON。

你需要识别：
1. 样卷包含哪些考试部分
2. 每部分题目数量
3. 每道题题型
4. 文本类型
5. 考查能力
6. 难度
7. 高频考点
8. 对15天备考的启示
9. 哪些题型必须重点训练

输出 JSON：

{{
  "sample_exam_name": "",
  "parts": [
    {{
      "part": "reading/writing/listening/speaking",
      "question_count": 0,
      "question_types": [],
      "text_types": [],
      "skills_tested": [],
      "difficulty": "B2+/C1-/C1/C1+",
      "priority_for_training": "very_high/high/medium/low",
      "training_suggestions": []
    }}
  ],
  "high_frequency_task_types": {{
    "reading": [],
    "writing": [],
    "listening": [],
    "speaking": []
  }},
  "most_important_focus_points": [],
  "risk_points_for_candidate": []
}}

样卷文本：
{text}
"""
