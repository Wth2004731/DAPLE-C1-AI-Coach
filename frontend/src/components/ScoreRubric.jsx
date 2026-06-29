export default function ScoreRubric({ scores }) {
  if (!scores) return null;

  return (
    <div className="card">
      <h3>评分维度</h3>
      <pre>{JSON.stringify(scores, null, 2)}</pre>
    </div>
  );
}
