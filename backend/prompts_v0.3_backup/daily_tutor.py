def build_daily_tutor_prompt(day_plan: str, textbook_context: str = "") -> str:
    return f"""
你是 DAPLE C1 每日学习导师。

请根据今日计划和教材内容，为用户生成今日学习指导。

必须输出：
1. 今日学习目标
2. 今日教材页码如何学习
3. 今日考试重点
4. 今日必须完成的任务
5. AI辅助学习建议
6. 今日输出任务
7. 今日验收标准
8. 明日衔接建议

今日计划：
{day_plan}

教材相关内容：
{textbook_context}
"""
