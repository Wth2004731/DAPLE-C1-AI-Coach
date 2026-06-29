import { useState } from "react";
import { api } from "../api";
import AIResponseBox from "../components/AIResponseBox";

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

function formatList(value) {
  if (!value) return [];
  if (Array.isArray(value)) return value;
  return [value];
}

function ManualReadingResult({ result }) {
  if (!result) return null;

  const paragraphStructure = formatList(result.paragraph_structure);
  const questionAnalysis = formatList(result.question_analysis);
  const c1LanguagePoints = formatList(result.c1_language_points);
  const strategy = result.reading_strategy_feedback || null;
  const connection = result.connection_to_daily_plan || null;

  return (
    <div className="card">
      <h2>AI 阅读反馈结果：你输入的材料</h2>
      <LabeledParagraph label="文章主旨" value={result.article_summary_cn} />

      {paragraphStructure.length > 0 && (
        <div>
          <h3>段落结构</h3>
          {paragraphStructure.map((p, idx) => (
            <ResultCard key={idx} title={p.paragraph || `段落 ${idx + 1}`}>
              <LabeledParagraph label="主要意思" value={p.main_idea_cn} />
              <LabeledParagraph label="段落功能" value={p.function_cn} />
            </ResultCard>
          ))}
        </div>
      )}

      {questionAnalysis.length > 0 && (
        <div>
          <h3>题目逐题讲解</h3>
          {questionAnalysis.map((q, idx) => (
            <ResultCard key={idx} title={`Q${q.question_number || idx + 1}｜${q.tested_skill || "阅读题"}`}>
              <LabeledParagraph label="题目" value={q.question_or_prompt} />
              <LabeledParagraph label="你的答案" value={q.user_answer} />
              <LabeledParagraph label="判断" value={q.answer_judgement_cn} />
              <LabeledParagraph label="正确答案 / 推断" value={q.correct_answer_or_inference} />
              <LabeledParagraph label="文本证据" value={q.textual_evidence} />
              <LabeledParagraph label="为什么可能错" value={q.why_user_may_be_wrong_cn} />
              <LabeledParagraph label="如何改正" value={q.how_to_fix_cn} />

              {formatList(q.option_analysis).length > 0 && (
                <div>
                  <h4>选项分析</h4>
                  {formatList(q.option_analysis).map((opt, optIdx) => (
                    <div key={optIdx} className="source-evidence">
                      <LabeledParagraph label="选项" value={opt.option} />
                      <LabeledParagraph label="判断" value={opt.judgement_cn} />
                      <LabeledParagraph label="原因" value={opt.reason_cn} />
                    </div>
                  ))}
                </div>
              )}
            </ResultCard>
          ))}
        </div>
      )}

      {c1LanguagePoints.length > 0 && (
        <div>
          <h3>C1 词汇 / 连接词 / 推断点</h3>
          {c1LanguagePoints.map((item, idx) => (
            <ResultCard key={idx} title={item.item || `语言点 ${idx + 1}`}>
              <LabeledParagraph label="类型" value={item.type} />
              <LabeledParagraph label="中文含义" value={item.meaning_cn} />
              <LabeledParagraph label="为什么对 C1 重要" value={item.why_important_for_c1_cn} />
              <LabeledParagraph label="原文例子" value={item.example_from_article} />
            </ResultCard>
          ))}
        </div>
      )}

      {strategy && (
        <div>
          <h3>阅读策略反馈</h3>
          <LabeledParagraph label="主要问题" value={strategy.main_problem_cn} />
          <LabeledParagraph label="应该保留" value={strategy.what_to_keep_cn} />
          <LabeledParagraph label="需要改进" value={strategy.what_to_improve_cn} />
          <LabeledParagraph label="下次训练建议" value={strategy.next_training_suggestion_cn} />
        </div>
      )}

      {connection && (
        <div>
          <h3>与每日计划的关系</h3>
          <LabeledParagraph label="相关 reading 重点" value={connection.related_reading_focus} />
          <LabeledParagraph label="相关计划天数" value={connection.related_plan_days} />
          <LabeledParagraph label="如何支持当前备考计划" value={connection.how_this_practice_supports_plan_cn} />
        </div>
      )}
    </div>
  );
}

function DailyReadingResult({ result }) {
  if (!result) return null;

  const focus = result.today_reading_focus || null;
  const tasks = formatList(result.recommended_textbook_or_sample_tasks);
  const practice = result.ai_generated_reading_practice || null;
  const questions = formatList(practice?.questions);
  const languagePoints = formatList(practice?.c1_language_points);

  return (
    <div className="card">
      <h2>今日阅读训练内容：根据每日建议生成</h2>

      {focus && (
        <ResultCard title={focus.focus_title || "今日阅读重点"}>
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

      {practice && (
        <div>
          <h3>AI 生成 C1 阅读练习</h3>
          <ResultCard title={practice.article_title || "C1 阅读文章"}>
            <LabeledParagraph label="级别" value={practice.article_level} />
            <LabeledParagraph label="文章" value={practice.article_text} />
          </ResultCard>

          {questions.length > 0 && (
            <div>
              <h3>练习题与讲解</h3>
              {questions.map((q, idx) => (
                <ResultCard key={idx} title={`Q${q.question_number || idx + 1}｜${q.question_type || "阅读题"}`}>
                  <LabeledParagraph label="题目" value={q.question} />
                  <LabeledParagraph label="选项" value={q.options} />
                  <LabeledParagraph label="答案 / 推断" value={q.answer_or_inference} />
                  <LabeledParagraph label="讲解" value={q.explanation_cn} />
                  <LabeledParagraph label="考查能力" value={q.tested_skill} />
                </ResultCard>
              ))}
            </div>
          )}

          {languagePoints.length > 0 && (
            <div>
              <h3>今日 C1 语言点</h3>
              {languagePoints.map((item, idx) => (
                <ResultCard key={idx} title={item.item || `语言点 ${idx + 1}`}>
                  <LabeledParagraph label="类型" value={item.type} />
                  <LabeledParagraph label="中文含义" value={item.meaning_cn} />
                  <LabeledParagraph label="例句" value={item.example} />
                </ResultCard>
              ))}
            </div>
          )}
        </div>
      )}

      <LabeledParagraph label="今日输出任务" value={result.today_output_task} />
      <LabeledParagraph label="自查清单" value={result.self_checklist} />
      <LabeledParagraph label="下一步建议" value={result.next_step_suggestion_cn} />
    </div>
  );
}

export default function ReadingCoach() {
  const [article, setArticle] = useState("");
  const [questions, setQuestions] = useState("");
  const [userAnswer, setUserAnswer] = useState("");
  const [day, setDay] = useState("");
  const [manualResult, setManualResult] = useState(null);
  const [dailyResult, setDailyResult] = useState(null);
  const [loadingManual, setLoadingManual] = useState(false);
  const [loadingDaily, setLoadingDaily] = useState(false);
  const [status, setStatus] = useState("");

  async function analyzeManual() {
    if (!article.trim()) {
      setStatus("请先输入阅读文章。");
      return;
    }

    setLoadingManual(true);
    setStatus("AI 正在分析你输入的阅读文章、题目和答案...");

    try {
      const res = await api.post("/api/reading/analyze-manual", {
        article,
        questions,
        user_answer: userAnswer,
        day: day ? Number(day) : null,
      });
      setManualResult(res.data);
      setStatus("手动阅读材料分析完成。");
    } catch (err) {
      setStatus("分析失败，请查看后端终端报错。");
      console.error(err);
    } finally {
      setLoadingManual(false);
    }
  }

  async function generateDailyTraining() {
    setLoadingDaily(true);
    setStatus("AI 正在根据考试重点和15天计划生成今日阅读训练...");

    try {
      const res = await api.post("/api/reading/daily-training", {
        day: day ? Number(day) : null,
      });
      setDailyResult(res.data);
      setStatus("今日阅读训练已生成。");
    } catch (err) {
      setStatus("生成今日阅读训练失败。请确认已经生成考试重点和15天计划。");
      console.error(err);
    } finally {
      setLoadingDaily(false);
    }
  }

  return (
    <div>
      <h1>AI 阅读理解训练</h1>
      <p>
        本页面分为两部分：第一部分用于你自己输入阅读文章、题目和答案，AI 直接给你修改意见；第二部分根据考试重点和15天计划，自动生成今日阅读训练内容。
      </p>

      <div className="card">
        <h2>第一部分：我自己输入阅读材料，AI 直接给修改意见</h2>
        <p className="small">适合你从教材、样卷或其他来源复制一篇阅读文章，再粘贴题目和自己的答案，让 AI 逐题讲解。</p>

        <h3>阅读文章</h3>
        <textarea rows={12} value={article} onChange={e => setArticle(e.target.value)} />

        <h3>题目 / 选项</h3>
        <textarea rows={6} value={questions} onChange={e => setQuestions(e.target.value)} />

        <h3>我的答案 / 我的理解</h3>
        <textarea rows={5} value={userAnswer} onChange={e => setUserAnswer(e.target.value)} />

        <button onClick={analyzeManual} disabled={loadingManual || !article.trim()}>
          AI 分析我的阅读答案
        </button>
      </div>

      <div className="card">
        <h2>第二部分：根据每日建议，AI 自动生成阅读训练</h2>
        <p className="small">系统会读取考试重点、15天计划、教材分析和样卷分析，自动生成当天阅读训练。可指定 Day，也可以留空让系统自动综合生成。</p>

        <h3>选择 Day（可选）</h3>
        <input
          type="number"
          min="1"
          max="15"
          value={day}
          onChange={e => setDay(e.target.value)}
          placeholder="例如 12"
        />

        <button onClick={generateDailyTraining} disabled={loadingDaily}>
          根据每日建议生成阅读训练
        </button>
      </div>

      {status && <p className="small">{status}</p>}

      <ManualReadingResult result={manualResult} />
      <DailyReadingResult result={dailyResult} />

      {(manualResult || dailyResult) && (
        <details className="card">
          <summary>原始 AI JSON 输出（调试用）</summary>
          <AIResponseBox data={{ manualResult, dailyResult }} />
        </details>
      )}
    </div>
  );
}
