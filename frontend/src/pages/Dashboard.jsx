import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import ProgressBar from "../components/ProgressBar";

export default function Dashboard() {
  const [progress, setProgress] = useState(null);
  const [plan, setPlan] = useState([]);

  async function load() {
    try {
      const p = await api.get("/api/progress/overview");
      setProgress(p.data);
    } catch {}

    try {
      const pl = await api.get("/api/plan/");
      setPlan(pl.data);
    } catch {}
  }

  useEffect(() => {
    load();
  }, []);

  const nextDay = plan.find(d => d.day) || null;

  return (
    <div>
      <h1>DAPLE C1 AI Sprint Coach</h1>

      <div className="grid-3">
        <div className="card">
          <h3>15天计划</h3>
          <div className="kpi">{plan.length || 0}</div>
          <p className="small">已生成的学习日数量</p>
        </div>

        <div className="card">
          <h3>训练记录</h3>
          <div className="kpi">
            {progress ? Object.values(progress.submissions || {}).reduce((a, b) => a + b, 0) : 0}
          </div>
          <p className="small">阅读/写作/听力/口语提交总数</p>
        </div>

        <div className="card">
          <h3>错误本</h3>
          <div className="kpi">{progress?.error_count || 0}</div>
          <p className="small">AI 已记录的问题数量</p>
        </div>
      </div>

      <div className="card">
        <h2>总体完成率</h2>
        <ProgressBar value={progress?.completion_rate || 0} />
      </div>

      <div className="card">
        <h2>下一步行动</h2>
        {!plan.length ? (
          <>
            <p>请先上传教材和真题样卷，然后生成考试重点与15天计划。</p>
            <Link to="/materials"><button>去上传材料</button></Link>
          </>
        ) : (
          <>
            <p>你的计划已生成，可以开始 Day {nextDay?.day || 1} 学习。</p>
            <Link to={`/day/${nextDay?.day || 1}`}><button>进入今日学习</button></Link>
            <Link to="/plan"><button className="secondary">查看15天计划</button></Link>
          </>
        )}
      </div>

      <div className="card">
        <h2>平台核心能力</h2>
        <ul className="list">
          <li>AI 自动拆解 DAPLE C1 教材结构。</li>
          <li>AI 自动分析真题样卷题型和高频考点。</li>
          <li>AI 生成 15 天冲刺计划。</li>
          <li>阅读、写作、听力、口语专项训练。</li>
          <li>错误本与学习进度追踪。</li>
        </ul>
      </div>
    </div>
  );
}
