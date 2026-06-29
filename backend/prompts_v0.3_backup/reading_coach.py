def build_reading_analysis_prompt(article: str, questions: str = "") -> str:
    return f"""
你是 DAPLE C1 阅读理解教练。

请分析下面阅读文章和题目。

输出 JSON：

{{
  "text_type": "",
  "topic": "",
  "structure": [],
  "main_idea": "",
  "author_attitude": "",
  "c1_vocabulary": [],
  "difficult_sentences": [
    {{
      "sentence": "",
      "structure_explanation": "",
      "meaning": "",
      "exam_value": ""
    }}
  ],
  "possible_exam_points": [],
  "question_analysis": [
    {{
      "question": "",
      "answer": "",
      "evidence": "",
      "why_correct": "",
      "why_other_options_wrong": "",
      "strategy": ""
    }}
  ],
  "new_practice_questions": []
}}

文章：
{article}

题目：
{questions}
"""
