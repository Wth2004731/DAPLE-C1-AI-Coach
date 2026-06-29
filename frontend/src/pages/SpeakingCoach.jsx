import { useState } from "react";
import { api } from "../api";
import AIResponseBox from "../components/AIResponseBox";

export default function SpeakingCoach() {
  const [topic, setTopic] = useState("");
  const [answer, setAnswer] = useState("");
  const [result, setResult] = useState(null);

  async function simulate() {
    const res = await api.post("/api/speaking/simulate", {
      topic,
      user_answer: answer
    });
    setResult(res.data);
  }

  return (
    <div>
      <h1>AI 口语模拟</h1>

      <div className="card">
        <h3>口语话题</h3>
        <textarea rows={4} value={topic} onChange={e => setTopic(e.target.value)} />

        <h3>你的回答，可先留空让 AI 提问</h3>
        <textarea rows={8} value={answer} onChange={e => setAnswer(e.target.value)} />

        <button onClick={simulate}>开始 / 继续口语模拟</button>
      </div>

      <AIResponseBox data={result} />
    </div>
  );
}
