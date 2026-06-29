import { useEffect, useState } from "react";
import { api } from "../api";
import ProgressBar from "../components/ProgressBar";

export default function Progress() {
  const [data, setData] = useState(null);

  async function load() {
    const res = await api.get("/api/progress/overview");
    setData(res.data);
  }

  useEffect(() => {
    load();
  }, []);

  if (!data) return <p>加载中...</p>;

  return (
    <div>
      <h1>学习进度</h1>

      <div className="card">
        <h3>总体完成率</h3>
        <ProgressBar value={data.completion_rate} />
        <p>已完成任务：{data.completed_tasks} / {data.total_tasks}</p>
      </div>

      <div className="card">
        <h3>专项训练次数</h3>
        <pre>{JSON.stringify(data.submissions, null, 2)}</pre>
      </div>

      <div className="card">
        <h3>错误数量</h3>
        <p>{data.error_count}</p>
      </div>
    </div>
  );
}
