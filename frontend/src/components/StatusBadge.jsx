export default function StatusBadge({ children, type = "default" }) {
  const colors = {
    default: "#6b7280",
    high: "#dc2626",
    very_high: "#991b1b",
    medium: "#d97706",
    low: "#059669",
    success: "#16a34a",
    warning: "#d97706",
    error: "#dc2626",
  };

  return (
    <span
      style={{
        display: "inline-block",
        padding: "4px 8px",
        borderRadius: "999px",
        background: colors[type] || colors.default,
        color: "white",
        fontSize: 12,
        marginRight: 8
      }}
    >
      {children}
    </span>
  );
}
