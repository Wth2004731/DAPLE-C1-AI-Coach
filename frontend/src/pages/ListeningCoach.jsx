import { useState } from "react";
import { api } from "../api";
import AIResponseBox from "../components/AIResponseBox";

export default function ListeningCoach() {
  const [transcript, setTranscript] = useState("");
  const [result, setResult] = useState(null);

  async function generatePractice() {
    const res = await api.post("/api/listening/practice", {
      transcript
    });
    setResult(res.data);
  }

  return (
    <div>
      <h1>AI 听力训练</h1>

      <div className="card">
        <h3>听力文本 / transcript</h3>
        <textarea rows={14} value={transcript} onChange={e => setTranscript(e.target.value)} />
        <button onClick={generatePractice}>生成听力训练</button>
      </div>

      <AIResponseBox data={result} />
    </div>
  );
}
