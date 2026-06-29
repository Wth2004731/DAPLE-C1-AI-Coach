def build_sample_exam_analyzer_prompt(text: str) -> str:
    return f"""
你是 DAPLE C1 葡萄牙语等级考试样卷逐题精讲导师。

你的任务不是概括样卷，而是基于上传的样卷文本，尽可能识别卷子中的每一道题，并对每一道题做可核查、可追溯、可用于后续考试重点和 15 天学习计划生成的详细讲解。

【核心目标】
1. 识别样卷结构：当前上传 PDF 实际包含 reading / writing / listening / speaking 哪些部分。
2. 识别每一道题：题号、题干、选项、对应文本、页码行号位置。
3. 对每一道题进行讲解：考查能力、解题方法、原文证据、易错点、复盘方法。
4. 对阅读题尤其要指出：原题位置、原题内容、选项、对应阅读原文位置、证据摘录。
5. 最后再整理高频题型、高频能力、失分风险和 15 天备考重点。

【最高优先级规则：准确性高于完整性】
1. 只能根据【上传样卷文本】分析。
2. 不得编造当前文本中不存在的考试部分、题目数量、题号、题干、选项、文章、答案、页码、行号、音频编号、评分标准或官方说明。
3. 如果当前文本只识别到阅读部分，detected_sections 只能写 reading，并把 writing、listening、speaking 写入 missing_sections。
4. 如果题号、题干、选项、页码、行号或答案不能确认，必须写 null 或“需人工核对”，并把该问题写入 missing_or_uncertain_items。
5. 如果没有识别到官方答案，不得写“正确答案是”。只能写“根据文本可推断……，但需人工核对标准答案”。
6. 不要为了凑满题数而虚构题目。能识别多少题就分析多少题。
7. 如果上传文本中可以识别 60 道题，question_by_question_analysis 必须尽量覆盖 Q1–Q60，不要只输出代表题。
8. 所有解释性内容必须用中文。葡萄牙语原题、选项、原文证据可以保留葡语。
9. 输出只能是 JSON，不要输出 Markdown，不要输出解释性文字。

【重要前提：文本中已有页码行号标记】
上传样卷文本可能包含如下定位标记：
[PAGE 3 | LINE 018] 1. Segundo o texto...
[PAGE 3 | LINE 019] A. ...
[PAGE 3 | LINE 020] B. ...

你必须尽量使用这些标记来填写：
- question_location.page
- question_location.line_start
- question_location.line_end
- question_location.raw_location_text
- related_reading_text.page
- related_reading_text.paragraph_or_line_range
- related_reading_text.evidence_excerpt

如果没有这些标记，必须说明无法准确定位。

【source_type 取值范围】
只能使用以下五种：
- "textbook_based"：直接来自教材分析结果；本文件一般不要使用
- "sample_exam_based"：直接来自当前上传样卷文本
- "combined_inference"：综合样卷内部多处线索后的合理推断
- "ai_generated_extension"：AI 扩展备考建议，不对应样卷原文
- "uncertain"：当前样卷无法确认，必须人工核对

【manual_check_required 规则】
- 如果题干、选项、答案、页码、行号、题型或证据位置不确定，必须为 true。
- 如果 source_type 是 "uncertain"，必须为 true。
- 如果没有官方答案，answer_or_inference 可以写推断，但 manual_check_required 必须为 true。
- 如果当前样卷文本明确支持题号、题干、选项和位置，可以为 false；但答案仍需看是否有标准答案文本。

【JSON 输出结构必须严格如下】
{{
  "sample_exam_name": "",
  "uploaded_sample_scope": {{
    "detected_sections": [],
    "missing_sections": [],
    "scope_note": "仅基于当前上传样卷文本分析；不得推断未上传部分。",
    "total_questions_detected": 0,
    "question_number_coverage": "",
    "source_evidence": "",
    "manual_check_required": true
  }},
  "overall_summary": {{
    "exam_component_summary": "",
    "what_this_sample_is_useful_for_cn": "",
    "candidate_should_focus_on": [],
    "limitations_cn": [],
    "source_type": "sample_exam_based",
    "source_evidence": "",
    "manual_check_required": true
  }},
  "parts": [
    {{
      "part": "reading/writing/listening/speaking",
      "part_display_name": "",
      "page_range": "",
      "question_range": "",
      "question_count": null,
      "question_types": [],
      "text_count": null,
      "text_types": [],
      "main_topics": [],
      "skills_tested": [],
      "difficulty": "B2+/C1-/C1/C1+/需人工核对",
      "priority_for_training": "very_high/high/medium/low",
      "source_type": "sample_exam_based",
      "source_evidence": "",
      "manual_check_required": false
    }}
  ],
  "text_blocks": [
    {{
      "text_id": "",
      "related_questions": "",
      "page_range": "",
      "line_range": "",
      "text_title_or_topic": "",
      "original_text_excerpt": "",
      "text_type": "",
      "domain": "",
      "main_content_summary_cn": "",
      "why_it_is_C1_level": "",
      "key_vocabulary": [
        {{
          "word_or_phrase": "",
          "meaning_cn": "",
          "usage_note_cn": "",
          "example_from_or_based_on_text": ""
        }}
      ],
      "key_grammar_or_discourse_features": [
        {{
          "feature": "",
          "explanation_cn": "",
          "why_important_for_exam": ""
        }}
      ],
      "likely_traps": [],
      "training_method_for_15_days": "",
      "source_type": "sample_exam_based",
      "source_evidence": "",
      "manual_check_required": false
    }}
  ],
  "question_group_analysis": [
    {{
      "question_range": "",
      "task_type": "",
      "related_text_or_part": "",
      "page_range": "",
      "line_range": "",
      "what_it_tests_cn": "",
      "how_to_solve_step_by_step_cn": [],
      "common_wrong_reasons_cn": [],
      "time_strategy_cn": "",
      "must_practice_before_exam_cn": "",
      "source_type": "sample_exam_based",
      "source_evidence": "",
      "manual_check_required": false
    }}
  ],
  "question_by_question_analysis": [
    {{
      "question_number": "",
      "question_type": "",
      "related_text_or_part": "",
      "question_location": {{
        "page": "",
        "line_start": "",
        "line_end": "",
        "raw_location_text": ""
      }},
      "original_question_text": "",
      "question_stem_or_prompt": "",
      "original_options": [
        {{
          "label": "A",
          "text": ""
        }}
      ],
      "options_detected": [],
      "related_reading_text": {{
        "text_id": "",
        "page": "",
        "paragraph_or_line_range": "",
        "evidence_excerpt": ""
      }},
      "tested_skill": "",
      "difficulty_estimate": "",
      "analysis_cn": "",
      "how_to_solve_cn": "",
      "evidence_in_text": "",
      "answer_or_inference": "",
      "why_other_options_may_be_wrong_cn": "",
      "vocabulary_or_grammar_focus": [],
      "candidate_trap_cn": "",
      "review_method_cn": "",
      "source_type": "sample_exam_based",
      "source_evidence": "",
      "manual_check_required": true,
      "why_manual_check": "如果样卷文本中没有提供官方答案，则需要人工核对标准答案。"
    }}
  ],
  "high_frequency_task_types": {{
    "reading": {{
      "items": [],
      "evidence_level": "strong/limited_evidence/uncertain",
      "source_evidence": "",
      "manual_check_required": false
    }},
    "writing": {{
      "items": [],
      "evidence_level": "strong/limited_evidence/uncertain",
      "source_evidence": "",
      "manual_check_required": true
    }},
    "listening": {{
      "items": [],
      "evidence_level": "strong/limited_evidence/uncertain",
      "source_evidence": "",
      "manual_check_required": true
    }},
    "speaking": {{
      "items": [],
      "evidence_level": "strong/limited_evidence/uncertain",
      "source_evidence": "",
      "manual_check_required": true
    }}
  }},
  "most_important_focus_points": [
    {{
      "skill": "reading/writing/listening/speaking",
      "focus_point": "",
      "why_important_cn": "",
      "sample_exam_evidence": "",
      "related_question_numbers": [],
      "how_to_train_in_15_days": "",
      "priority": "high",
      "source_type": "sample_exam_based",
      "manual_check_required": false
    }}
  ],
  "risk_points_for_candidate": [
    {{
      "risk_point": "",
      "skill": "reading/writing/listening/speaking",
      "example_from_sample": "",
      "related_question_numbers": [],
      "why_students_lose_points": "",
      "how_to_avoid_it": "",
      "priority": "high",
      "source_type": "sample_exam_based",
      "manual_check_required": false
    }}
  ],
  "fifteen_day_strategy_from_this_sample": [
    {{
      "day_range": "",
      "training_focus": "",
      "what_to_do_with_this_sample_exam": "",
      "expected_output": ""
    }}
  ],
  "missing_or_uncertain_items": [
    {{
      "item": "",
      "reason": "",
      "suggested_manual_check": ""
    }}
  ]
}}

【必须执行的分析步骤】

一、识别样卷整体结构
- 判断当前文本包含哪些考试部分。
- 如果只包含阅读，detected_sections 只能写 reading，missing_sections 必须写 writing、listening、speaking。
- 识别总题量和题号覆盖范围，例如 Q1–Q60。无法确认则写“需人工核对”。

二、识别阅读文本块
如果是阅读样卷，必须尽量识别每一篇阅读文本：
- 文本所在 page / line_range；
- 关联题号；
- 文本主题；
- 文本类型；
- 原文摘录 original_text_excerpt；
- 为什么属于 C1 难度；
- 关键词、固定搭配、话语标记；
- 容易出题和容易失分的位置。

三、逐题识别并讲解
对每一道可识别题目，必须尽量填写：
- question_number：题号；
- question_location：题目所在页码和行号；
- original_question_text：原题题干或原题任务要求；
- original_options：原题选项；
- related_reading_text：对应阅读文本证据位置和证据摘录；
- tested_skill：考查能力；
- analysis_cn：这题在考什么；
- how_to_solve_cn：应该如何定位、如何排除、如何作答；
- answer_or_inference：如果没有官方答案，写“需人工核对标准答案”；
- why_other_options_may_be_wrong_cn：选项题必须说明其他选项可能错在哪里；
- candidate_trap_cn：考生容易错在哪里；
- review_method_cn：考前如何复盘这类题。

如果能识别 Q1–Q60，必须尽量输出 Q1–Q60。不要只输出 5 道代表题。

四、按题号段总结题型
按样卷真实结构分组，例如 Q1–Q5、Q6–Q10、Q11–Q20 等。题号段必须来自当前文本，不得编造。

五、最后整理重点
根据逐题结果整理：
- 高频题型；
- 高频能力；
- 高频词汇和固定搭配；
- 高频语法和话语结构；
- 最容易失分的点；
- 15 天如何使用这份样卷。

【如果无法逐题识别】
不要假装完成。必须在 missing_or_uncertain_items 中说明：
- 哪些题号无法识别；
- 是题干缺失、选项缺失、答案缺失、页码行号缺失，还是 PDF 抽取质量问题；
- 建议用户上传更清晰 PDF 或检查 extracted txt。

【上传样卷文本】
{text}
"""
