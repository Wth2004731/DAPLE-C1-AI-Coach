export default function ProgressBar({ value = 0 }) {
  const percent = Math.round(value * 100);

  return (
    <div style={{ background: "#e5e7eb", borderRadius: 999, overflow: "hidden" }}>
      <div
        style={{
          width: `${percent}%`,
          background: "#2563eb",
          color: "white",
          padding: "6px",
          textAlign: "center"
        }}
      >
        {percent}%
      </div>
    </div>
  );
}
