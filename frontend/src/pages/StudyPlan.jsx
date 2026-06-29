import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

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

function PlanItem({ item, textKey = "task" }) {
  const text = item?.[textKey] || item?.task || item?.item || String(item || "");

  return (
    <li className={item?.manual_check_required ? "plan-item needs-check" : "plan-item"}>
      <div className="plan-item-header">
        <SourceBadge item={item} />
      </div>
      <div className="plan-item-text">{text}</div>
      <SourceEvidence item={item} />
      {item?.manual_check_required && (
        <p className="manual-warning">
          使用前请核对原 PDF：该内容可能包含教材页码、Activity 编号、Audio 编号、checklist、字数或考试时间等未确认信息。
        </p>
      )}
    </li>
  );
}

function PlanSection({ title, items = [], textKey = "task" }) {
  if (!items.length) return null;

  return (
    <div className="plan-section">
      <h3>{title}</h3>
      <ul className="plan-list">
        {items.map((item, index) => (
          <PlanItem key={index} item={item} textKey={textKey} />
        ))}
      </ul>
    </div>
  );
}

export default function StudyPlan() {
  const [days, setDays] = useState([]);

  async function loadPlan() {
    const res = await api.get("/api/plan/");
    setDays(res.data);
  }

  useEffect(() => {
    loadPlan();
  }, []);

  return (
    <div>
      <h1>15天 DAPLE C1 冲刺计划</h1>

      <div className="card">
        <h2>来源与核对说明</h2>
        <p>
          本页面会显示每项学习任务的来源类型。带有“需要人工核对”的任务，表示其中可能包含教材页码、Activity 编号、Audio 编号、官方时间或字数要求，使用前应回到原 PDF 中确认。
        </p>
        <div className="source-legend">
          <span className="source-badge warning">⚠️ 需要人工核对</span>
          <span className="source-badge ai">🤖 AI 生成练习</span>
          <span className="source-badge inference">🔎 综合推断</span>
          <span className="source-badge textbook">📘 教材依据</span>
          <span className="source-badge sample">📝 样卷依据</span>
        </div>
      </div>

      {!days.length && (
        <div className="card">
          <p>还没有生成计划。请先到“材料分析”页面生成15天计划。</p>
        </div>
      )}

      <div className="grid">
        {days.map((day) => (
          <div className="card" key={day.day}>
            <h2>Day {day.day}: {day.title}</h2>
            <p><b>页码：</b>{day.pages}</p>
            <p><b>考试部分：</b>{day.exam_part}</p>
            <p><b>预计用时：</b>{day.estimated_time_minutes} 分钟</p>
            <p><b>目标：</b>{day.goal}</p>

            <PlanSection title="教材 / 样卷任务" items={day.tasks || []} textKey="task" />
            <PlanSection title="AI 扩展练习" items={day.ai_tasks || []} textKey="task" />
            <PlanSection title="完成检查清单" items={day.checklist || []} textKey="item" />

            <hr />
            <p><b>输出：</b>{day.output_requirement}</p>
            <Link to={`/day/${day.day}`}>
              <button>进入学习</button>
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
