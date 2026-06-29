def build_focus_builder_prompt(textbook_analysis: str, sample_analysis: str) -> str:
    return f"""
你是 DAPLE C1 备考规划专家。

请基于【教材分析】和【真题样卷分析】，生成 DAPLE C1 15天冲刺备考重点。

优先级规则：
1. 真题样卷出现的题型优先级最高
2. 教材中明确说明的考试部分优先
3. 写作和口语要重点强化
4. 15天内必须高效取舍
5. 生成的重点必须能转化成每日任务

输出 JSON：

{{
  "overall_strategy": "",
  "skill_weights": {{
    "reading": 0,
    "writing": 0,
    "listening": 0,
    "speaking": 0
  }},
  "focus_points": [
    {{
      "skill": "reading/writing/listening/speaking",
      "focus_point": "",
      "priority": "very_high/high/medium/low",
      "evidence_from_textbook": "",
      "evidence_from_sample_exam": "",
      "training_method": "",
      "recommended_days": []
    }}
  ],
  "must_practice_tasks": [],
  "must_memorize_expressions": [],
  "risk_warnings": []
}}

教材分析：
{textbook_analysis}

样卷分析：
{sample_analysis}
"""
