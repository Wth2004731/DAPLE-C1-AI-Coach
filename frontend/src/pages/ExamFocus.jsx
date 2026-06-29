import { useEffect, useState } from "react";
import { api } from "../api";
import StatusBadge from "../components/StatusBadge";

const skillNames = {
  reading: "阅读理解",
  writing: "写作",
  listening: "听力理解",
  speaking: "口语表达",
};

export default function ExamFocus() {
  const [focuses, setFocuses] = useState([]);

  async function loadFocus() {
    const res = await api.get("/api/analysis/focus");
    setFocuses(res.data);
  }

  useEffect(() => {
    loadFocus();
  }, []);

  const grouped = focuses.reduce((acc, item) => {
    acc[item.skill] = acc[item.skill] || [];
    acc[item.skill].push(item);
    return acc;
  }, {});

  return (
    <div>
      <h1>DAPLE C1 考试重点</h1>

      {!focuses.length && (
        <div className="card">
          <p>还没有考试重点。请先在“材料分析”页面完成教材分析、样卷分析和考试重点生成。</p>
        </div>
      )}

      {Object.entries(grouped).map(([skill, items]) => (
        <div className="card" key={skill}>
          <h2>{skillNames[skill] || skill}</h2>
          {items.map(f => (
            <div className="card" key={f.id}>
              <h3>
                <StatusBadge type={f.priority}>{f.priority}</StatusBadge>
                {f.focus_point}
              </h3>
              <p><b>训练方式：</b>{f.training_method}</p>
              <p><b>推荐天数：</b>{Array.isArray(f.recommended_days) ? f.recommended_days.join(", ") : f.recommended_days}</p>
              <details>
                <summary>查看依据</summary>
                <pre>{typeof f.evidence === "string" ? f.evidence : JSON.stringify(f.evidence, null, 2)}</pre>
              </details>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
