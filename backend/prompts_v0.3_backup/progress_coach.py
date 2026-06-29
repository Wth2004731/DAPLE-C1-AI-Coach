def build_progress_coach_prompt(progress: str, errors: str) -> str:
    return f"""
你是 DAPLE C1 学习进度诊断教练。

请根据用户当前学习进度和错误本，生成复盘报告。

输出内容：
1. 当前总体进度
2. 阅读、写作、听力、口语分别的问题
3. 高频错误
4. 明日学习建议
5. 需要额外强化的题型
6. 考前风险提醒

学习进度：
{progress}

错误本：
{errors}
"""
