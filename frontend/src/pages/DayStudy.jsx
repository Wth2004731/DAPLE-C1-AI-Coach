import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";
import SectionCard from "../components/SectionCard";
import AIResponseBox from "../components/AIResponseBox";

function getSourceLabel(item = {}) {
  if (item.manual_check_required) {
    return {
      icon: "⚠️",
      text: "需要人工核对",
      className: "source-badge warning",
    };
  }

  if (item.source_type === "ai_generated_extension") {
    return {
      icon: "🤖",
      text: "AI 生成练习",
      className: "source-badge ai",
    };
  }

  if (item.source_type === "textbook_based") {
    return {
      icon: "📘",
      text: "教材依据",
      className: "source-badge textbook",
    };
  }

  if (item.source_type === "sample_exam_based") {
    return {
      icon: "📝",
      text: "样卷依据",
      className: "source-badge sample",
    };
  }

  if (item.source_type === "combined_inference") {
    return {
      icon: "🔎",
      text: "综合推断",
      className: "source-badge inference",
    };
  }

  return {
    icon: "❔",
    text: "来源不确定",
    className: "source-badge uncertain",
  };
}

function getItemText(item, textKey = "task") {
  if (typeof item === "string") return item;
  if (!item) return "";
  return item[textKey] || item.task || item.item || String(item);
}

function SourceBadge({ item }) {
  const label = getSourceLabel(item);

  return (
    <span className={label.className}>
      {label.icon} {label.text}
    </span>
  );
}

function SourceEvidence({ item }) {
  if (!item?.source_evidence) return null;

  return (
    <p className="source-evidence">
      <b>来源说明：</b>{item.source_evidence}
    </p>
  );
}

function TaskCard({ item, index, textKey = "task", onComplete }) {
  const text = getItemText(item, textKey);
  const isObject = typeof item === "object" && item !== null;

  return (
    <div className={item?.manual_check_required ? "plan-item needs-check" : "plan-item"}>
      <div className="plan-item-header">
        <SourceBadge item={isObject ? item : { source_type: "uncertain", manual_check_required: true }} />
      </div>
      <div className="plan-item-text">
        {index + 1}. {text}
      </div>
      {isObject && <SourceEvidence item={item} />}
      {item?.manual_check_required && (
        <p className="manual-warning">
          使用前请核对原 PDF：该内容可能包含教材页码、Activity 编号、Audio 编号、checklist、字数或考试时间等未确认信息。
        </p>
      )}
      {onComplete && (
        <button onClick={() => onComplete(text)}>标记完成</button>
      )}
    </div>
  );
}

function TaskList({ items = [], textKey = "task", onComplete }) {
  if (!items.length) return <p className="small">暂无任务。</p>;

  return (
    <div>
      {items.map((item, idx) => (
        <TaskCard
          key={idx}
          item={item}
          index={idx}
          textKey={textKey}
          onComplete={onComplete}
        />
      ))}
    </div>
  );
}

export default function DayStudy() {
  const { day } = useParams();
  const [plan, setPlan] = useState(null);
  const [explanation, setExplanation] = useState(null);
  const [reflection, setReflection] = useState("");

  async function loadDay() {
    const res = await api.get(`/api/plan/${day}`);
    setPlan(res.data);
  }

  async function explainDay() {
    const res = await api.post("/api/daily/explain", { day: Number(day) });
    setExplanation(res.data.explanation);
  }

  async function completeTask(taskName) {
    await api.post("/api/progress/update", {
      day: Number(day),
      task_name: taskName,
      completed: true,
      time_spent_minutes: 0,
      reflection: ""
    });
    alert("已记录完成");
  }

  async function submitReflection() {
    await api.post("/api/progress/update", {
      day: Number(day),
      task_name: `Day ${day} 复盘`,
      completed: true,
      time_spent_minutes: 0,
      reflection
    });
    alert("复盘已保存");
  }

  useEffect(() => {
    loadDay();
  }, [day]);

  if (!plan) return <p>加载中...</p>;

  return (
    <div>
      <h1>Day {plan.day}: {plan.title}</h1>

      <SectionCard title="今日学习总览">
        <p><b>教材页码：</b>{plan.pages}</p>
        <p><b>考试部分：</b>{plan.exam_part}</p>
        <p><b>学习目标：</b>{plan.goal}</p>
        <p><b>输出任务：</b>{plan.output_requirement}</p>
        <p><b>预计用时：</b>{plan.estimated_time_minutes} 分钟</p>
        <button onClick={explainDay}>AI 讲解今日教材与任务</button>
      </SectionCard>

      <SectionCard title="来源与核对说明">
        <p>
          单日学习页面会同步显示每项任务的来源类型。带有“需要人工核对”的任务，表示其中可能包含未确认的教材页码、Activity 编号、Audio 编号、checklist、字数或考试时间。
        </p>
        <div className="source-legend">
          <span className="source-badge warning">⚠️ 需要人工核对</span>
          <span className="source-badge ai">🤖 AI 生成练习</span>
          <span className="source-badge inference">🔎 综合推断</span>
          <span className="source-badge textbook">📘 教材依据</span>
          <span className="source-badge sample">📝 样卷依据</span>
        </div>
      </SectionCard>

      <div className="grid">
        <SectionCard title="今日任务">
          <TaskList items={plan.tasks || []} textKey="task" onComplete={completeTask} />
        </SectionCard>

        <SectionCard title="AI 辅助任务">
          <TaskList items={plan.ai_tasks || []} textKey="task" />
        </SectionCard>
      </div>

      <SectionCard title="验收标准">
        <TaskList items={plan.checklist || []} textKey="item" />
      </SectionCard>

      <SectionCard title="今日复盘">
        <textarea rows={5} value={reflection} onChange={e => setReflection(e.target.value)} placeholder="写下今天的问题、薄弱点、明天需要加强的内容..." />
        <button onClick={submitReflection}>保存复盘</button>
      </SectionCard>

      <AIResponseBox data={explanation} />
    </div>
  );
}
