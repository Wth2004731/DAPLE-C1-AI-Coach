export default function AIResponseBox({ data }) {
  if (!data) return null;

  return (
    <div className="card">
      <h3>AI 输出结果</h3>
      <pre>{typeof data === "string" ? data : JSON.stringify(data, null, 2)}</pre>
    </div>
  );
}
