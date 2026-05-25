type RiskLevel = "low" | "medium" | "high";

interface RiskBadgeProps {
  level: RiskLevel;
}

const CONFIG: Record<RiskLevel, { label: string; style: React.CSSProperties }> = {
  low: {
    label: "Low Risk",
    style: { background: "var(--teal-bg)", color: "var(--primary)" },
  },
  medium: {
    label: "Medium - Attention Suggested",
    style: { background: "#fef3c7", color: "#b45309" }, // amber
  },
  high: {
    label: "High - Please See a Doctor Soon",
    style: { background: "#fee2e2", color: "#b91c1c" }, // red
  },
};

export default function RiskBadge({ level }: RiskBadgeProps) {
  const { label, style } = CONFIG[level];
  return (
    <span 
      className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border"
      style={{ ...style, borderColor: "currentColor" }}
    >
      {label}
    </span>
  );
}

