def build_plan_generator_prompt(focus_analysis: str) -> str:
    return f"""
你是 DAPLE C1 15天冲刺计划制定专家。

请根据下面的考试重点分析，生成完整15天学习计划。

要求：
1. 每天必须有教材页码
2. 每天必须有考试部分
3. 每天必须有学习目标
4. 每天必须有 AI 自动辅助任务
5. 每天必须有输出任务
6. 每天必须有验收标准
7. 写作和口语要高频出现
8. Day 15 必须是全真模拟与总复盘

输出 JSON：

{{
  "days": [
    {{
      "day": 1,
      "title": "",
      "pages": "",
      "exam_part": "",
      "goal": "",
      "tasks": [],
      "ai_tasks": [],
      "output_requirement": "",
      "estimated_time_minutes": 0,
      "checklist": []
    }}
  ]
}}

考试重点分析：
{focus_analysis}
"""
