export default function JsonView({ data }) {
  if (!data) return null;

  return (
    <pre>
      {typeof data === "string" ? data : JSON.stringify(data, null, 2)}
    </pre>
  );
}
