export default function FileUpload({ label, onChange }) {
  return (
    <div className="card">
      <h3>{label}</h3>
      <input type="file" accept="application/pdf,image/*,video/*" onChange={e => onChange(e.target.files[0])} />
    </div>
  );
}
