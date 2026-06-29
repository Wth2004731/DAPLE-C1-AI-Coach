def build_listening_prompt(transcript: str) -> str:
    return f"""
你是 DAPLE C1 听力训练教练。

请基于下面听力文本生成训练任务。

输出 JSON：

{{
  "listening_topic": "",
  "pre_listening_keywords": [],
  "main_idea": "",
  "detail_questions": [],
  "inference_questions": [],
  "dictation_sentences": [],
  "distractor_analysis": [],
  "answer_key": [],
  "training_advice": ""
}}

听力文本：
{transcript}
"""
