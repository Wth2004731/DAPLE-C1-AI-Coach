def build_writing_feedback_prompt(task: str, user_text: str) -> str:
    return f"""
你是 DAPLE C1 葡萄牙语写作考官。

请根据 C1 写作标准批改用户作文。

必须评价：
1. Task Fulfilment 任务完成度
2. Text Organization 篇章结构
3. Coherence and Cohesion 连贯衔接
4. Lexical Range 词汇丰富度
5. Grammatical Range and Accuracy 语法范围与准确性
6. Register and Pragmatic Appropriateness 语体与语用得体性

输出 JSON：

{{
  "overall_score": 0,
  "level_estimate": "B2+/C1-/C1",
  "dimension_scores": {{
    "task_fulfilment": 0,
    "organization": 0,
    "coherence": 0,
    "lexical_range": 0,
    "grammar": 0,
    "register": 0
  }},
  "main_problems": [],
  "sentence_level_corrections": [
    {{
      "original": "",
      "corrected": "",
      "reason": "",
      "c1_upgrade": ""
    }}
  ],
  "improved_version": "",
  "useful_c1_expressions": [],
  "next_training_task": "",
  "errors_for_notebook": [
    {{
      "error_type": "",
      "original": "",
      "corrected": "",
      "explanation": ""
    }}
  ]
}}

写作题目：
{task}

用户作文：
{user_text}
"""
