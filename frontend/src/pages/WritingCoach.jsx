import { useState } from "react";
import { api } from "../api";
import AIResponseBox from "../components/AIResponseBox";

function formatList(value) {
  if (!value) return [];
  if (Array.isArray(value)) return value;
  return [value];
}

function LabeledParagraph({ label, value }) {
  if (value === null || value === undefined || value === "") return null;

  if (Array.isArray(value)) {
    return (
      <div>
        <b>{label}：</b>
        <ul className="list">
          {value.map((item, idx) => (
            <li key={idx}>{typeof item === "object" ? JSON.stringify(item, null, 2) : String(item)}</li>
          ))}
        </ul>
      </div>
    );
  }

  if (typeof value === "object") {
    return (
      <div>
        <b>{label}：</b>
        <pre>{JSON.stringify(value, null, 2)}</pre>
      </div>
    );
  }

  return <p><b>{label}：</b>{String(value)}</p>;
}

function ResultCard({ title, children }) {
  return (
    <div className="plan-item">
      <h3>{title}</h3>
      {children}
    </div>
  );
}

function ManualWritingResult({ result }) {
  if (!result) return null;

  const overall = result.overall_feedback || {};
  const rubric = result.rubric_feedback || {};
  const corrections = formatList(result.sentence_level_corrections);
  const expressions = formatList(result.c1_upgrade_expressions);
  const rewritten = result.rewritten_version || null;
  const nextPlan = result.next_writing_training_plan || null;
  const connection = result.connection_to_daily_plan || null;

  return (
    <div className="card">
      <h2>AI 写作批改结果：你输入的作文</h2>

      <LabeledParagraph label="识别写作类型" value={result.detected_writing_type} />
      <LabeledParagraph label="题目理解" value={result.task_understanding_cn} />

      <h3>总体评价</h3>
      <LabeledParagraph label="非官方水平估计" value={overall.estimated_level_non_official} />
      <LabeledParagraph label="主要优点" value={overall.main_strengths_cn} />
      <LabeledParagraph label="主要问题" value={overall.main_problems_cn} />
      <LabeledParagraph label="最优先修改点" value={overall.top_priority_to_fix_cn} />

      <h3>分项反馈</h3>
      {Object.entries(rubric).map(([key, item]) => (
        <ResultCard key={key} title={key}>
          <LabeledParagraph label="判断" value={item?.judgement_cn} />
          <LabeledParagraph label="问题" value={item?.problems_cn} />
          <LabeledParagraph label="如何改进" value={item?.how_to_improve_cn} />
        </ResultCard>
      ))}

      {corrections.length > 0 && (
        <div>
          <h3>逐句 / 局部修改</h3>
          {corrections.map((item, idx) => (
            <ResultCard key={idx} title={item.problem_type || `修改 ${idx + 1}`}>
              <LabeledParagraph label="原句" value={item.original} />
              <LabeledParagraph label="问题" value={item.problem_cn} />
              <LabeledParagraph label="修改后" value={item.improved_version} />
              <LabeledParagraph label="解释" value={item.explanation_cn} />
            </ResultCard>
          ))}
        </div>
      )}

      {expressions.length > 0 && (
        <div>
          <h3>C1 提升表达</h3>
          {expressions.map((item, idx) => (
            <ResultCard key={idx} title={item.c1_expression || `表达 ${idx + 1}`}>
              <LabeledParagraph label="原表达 / 简单表达" value={item.original_or_simple_expression} />
              <LabeledParagraph label="C1表达" value={item.c1_expression} />
              <LabeledParagraph label="用法说明" value={item.usage_note_cn} />
            </ResultCard>
          ))}
        </div>
      )}

      {rewritten && (
        <div>
          <h3>修改后版本</h3>
          <LabeledParagraph label="说明" value={rewritten.note_cn} />
          <LabeledParagraph label="改写文本" value={rewritten.text} />
        </div>
      )}

      {nextPlan && (
        <div>
          <h3>下一步写作训练</h3>
          <LabeledParagraph label="下一步练什么" value={nextPlan.what_to_practice_next_cn} />
          <LabeledParagraph label="具体练习" value={nextPlan.specific_exercise_cn} />
          <LabeledParagraph label="与 DAPLE C1 的关系" value={nextPlan.connection_to_daple_c1_cn} />
        </div>
      )}

      {connection && (
        <div>
          <h3>与每日计划的关系</h3>
          <LabeledParagraph label="相关 writing 重点" value={connection.related_writing_focus} />
          <LabeledParagraph label="相关计划天数" value={connection.related_plan_days} />
          <LabeledParagraph label="如何支持当前备考计划" value={connection.how_this_practice_supports_plan_cn} />
        </div>
      )}
    </div>
  );
}

function DailyWritingResult({ result }) {
  if (!result) return null;

  const focus = result.today_writing_focus || null;
  const tasks = formatList(result.recommended_textbook_or_sample_tasks);
  const writingTask = result.ai_generated_writing_task || null;
  const structure = formatList(writingTask?.suggested_structure);
  const expressions = formatList(writingTask?.c1_expressions);
  const reference = writingTask?.reference_answer || null;

  return (
    <div className="card">
      <h2>今日写作训练内容：根据每日建议生成</h2>

      {focus && (
        <ResultCard title={focus.focus_title || "今日写作重点"}>
          <LabeledParagraph label="为什么今天练这个" value={focus.why_today_cn} />
          <LabeledParagraph label="来源" value={focus.source_type} />
          <LabeledParagraph label="证据" value={focus.source_evidence} />
          {focus.manual_check_required && <p className="manual-warning">需要回到原 PDF 人工核对。</p>}
        </ResultCard>
      )}

      {tasks.length > 0 && (
        <div>
          <h3>推荐教材 / 样卷任务</h3>
          {tasks.map((task, idx) => (
            <ResultCard key={idx} title={task.task || `任务 ${idx + 1}`}>
              <LabeledParagraph label="位置" value={task.pages_or_location} />
              <LabeledParagraph label="怎么用" value={task.how_to_use_cn} />
              <LabeledParagraph label="来源" value={task.source_type} />
              <LabeledParagraph label="证据" value={task.source_evidence} />
              {task.manual_check_required && <p className="manual-warning">使用前需要人工核对教材或样卷原文。</p>}
            </ResultCard>
          ))}
        </div>
      )}

      {writingTask && (
        <div>
          <h3>AI 生成 DAPLE C1 写作任务</h3>
          <ResultCard title={writingTask.writing_type || "写作任务"}>
            <LabeledParagraph label="题目" value={writingTask.task_prompt} />
            <LabeledParagraph label="长度建议" value={writingTask.word_limit_or_length_guidance} />
            <LabeledParagraph label="要求" value={writingTask.requirements_cn} />
          </ResultCard>

          {structure.length > 0 && (
            <div>
              <h3>建议结构</h3>
              {structure.map((item, idx) => (
                <ResultCard key={idx} title={item.part || `部分 ${idx + 1}`}>
                  <LabeledParagraph label="功能" value={item.function_cn} />
                  <LabeledParagraph label="可用表达" value={item.useful_expressions} />
                </ResultCard>
              ))}
            </div>
          )}

          {expressions.length > 0 && (
            <div>
              <h3>C1 可用表达</h3>
              {expressions.map((item, idx) => (
                <ResultCard key={idx} title={item.expression || `表达 ${idx + 1}`}>
                  <LabeledParagraph label="中文含义" value={item.meaning_cn} />
                  <LabeledParagraph label="用法说明" value={item.usage_note_cn} />
                </ResultCard>
              ))}
            </div>
          )}

          <LabeledParagraph label="自查清单" value={writingTask.self_checklist} />

          {reference && (
            <div>
              <h3>AI 参考范文</h3>
              <LabeledParagraph label="说明" value={reference.note_cn} />
              <LabeledParagraph label="参考文本" value={reference.text} />
            </div>
          )}
        </div>
      )}

      <LabeledParagraph label="今日输出任务" value={result.today_output_task} />
      <LabeledParagraph label="下一步建议" value={result.next_step_suggestion_cn} />
    </div>
  );
}

export default function WritingCoach() {
  const [task, setTask] = useState("");
  const [userText, setUserText] = useState("");
  const [writingType, setWritingType] = useState("");
  const [day, setDay] = useState("");
  const [manualResult, setManualResult] = useState(null);
  const [dailyResult, setDailyResult] = useState(null);
  const [loadingManual, setLoadingManual] = useState(false);
  const [loadingDaily, setLoadingDaily] = useState(false);
  const [status, setStatus] = useState("");

  async function analyzeManual() {
    if (!userText.trim()) {
      setStatus("请先输入你的葡语作文。");
      return;
    }

    setLoadingManual(true);
    setStatus("AI 正在批改你的作文...");

    try {
      const res = await api.post("/api/writing/analyze-manual", {
        task,
        user_text: userText,
        writing_type: writingType,
        day: day ? Number(day) : null,
      });
      setManualResult(res.data);
      setStatus("作文批改完成。");
    } catch (err) {
      setStatus("作文批改失败，请查看后端终端报错。");
      console.error(err);
    } finally {
      setLoadingManual(false);
    }
  }

  async function generateDailyTraining() {
    setLoadingDaily(true);
    setStatus("AI 正在根据考试重点和15天计划生成今日写作训练...");

    try {
      const res = await api.post("/api/writing/daily-training", {
        day: day ? Number(day) : null,
        writing_type: writingType,
      });
      setDailyResult(res.data);
      setStatus("今日写作训练已生成。");
    } catch (err) {
      setStatus("生成今日写作训练失败。请确认已经生成考试重点和15天计划。");
      console.error(err);
    } finally {
      setLoadingDaily(false);
    }
  }

  return (
    <div>
      <h1>AI 写作批改</h1>
      <p>
        本页面分为两部分：第一部分用于你自己输入写作题目和作文，AI 直接批改；第二部分根据考试重点和15天计划，自动生成今日写作训练内容。
      </p>

      <div className="card">
        <h2>第一部分：我自己输入作文，AI 直接批改</h2>

        <h3>写作类型（可选）</h3>
        <select value={writingType} onChange={e => setWritingType(e.target.value)}>
          <option value="">不指定</option>
          <option value="formal_letter">Formal letter 正式书信</option>
          <option value="argumentative_essay">Argumentative essay 议论文</option>
          <option value="narrative_essay">Narrative essay 叙事文</option>
          <option value="sentence_rewriting">Sentence rewriting 句型转换</option>
          <option value="other">其他</option>
        </select>

        <h3>关联 Day（可选）</h3>
        <input
          type="number"
          min="1"
          max="15"
          value={day}
          onChange={e => setDay(e.target.value)}
          placeholder="例如 6"
        />

        <h3>写作题目</h3>
        <textarea rows={5} value={task} onChange={e => setTask(e.target.value)} />

        <h3>你的葡语作文</h3>
        <textarea rows={12} value={userText} onChange={e => setUserText(e.target.value)} />

        <button onClick={analyzeManual} disabled={loadingManual || !userText.trim()}>
          AI 批改我的作文
        </button>
      </div>

      <div className="card">
        <h2>第二部分：根据每日建议，AI 自动生成写作训练</h2>
        <p className="small">系统会读取考试重点、15天计划、教材分析和样卷分析，自动生成当天写作训练。可指定 Day 和写作类型，也可以留空让系统综合生成。</p>

        <button onClick={generateDailyTraining} disabled={loadingDaily}>
          根据每日建议生成写作训练
        </button>
      </div>

      {status && <p className="small">{status}</p>}

      <ManualWritingResult result={manualResult} />
      <DailyWritingResult result={dailyResult} />

      {(manualResult || dailyResult) && (
        <details className="card">
          <summary>原始 AI JSON 输出（调试用）</summary>
          <AIResponseBox data={{ manualResult, dailyResult }} />
        </details>
      )}
    </div>
  );
}
