import {
  CreditCard, RefreshCw, Banknote, ShieldCheck, Zap,
  Smartphone, Globe, Landmark, Repeat, Search, Lock,
  Gauge, Star, RotateCcw, FileText, BarChart2, Share2,
  ExternalLink, Brain,
} from "lucide-react";

const ICONS = {
  CreditCard, RefreshCw, Banknote, ShieldCheck, Zap,
  Smartphone, Globe, Landmark, Repeat, Search, Lock,
  Gauge, Star, RotateCcw, FileText, BarChart2, Share2, Brain,
};

const PRIORITY_STYLES = {
  critical: { bg: "#FEF2F2", border: "#FECACA", badge: "#EF4444", label: "Critical" },
  high: { bg: "#FFFBEB", border: "#FDE68A", badge: "#F59E0B", label: "High Impact" },
  medium: { bg: "#F0FDF4", border: "#BBF7D0", badge: "#10B981", label: "Medium" },
  low: { bg: "#F9FAFB", border: "#E5E7EB", badge: "#9CA3AF", label: "Low" },
};

export default function RecommendationCard({ rec, isRazorpay }) {
  const pStyle = PRIORITY_STYLES[rec.priority] || PRIORITY_STYLES.low;
  const IconComponent = ICONS[rec.icon];

  return (
    <div
      style={{
        background: isRazorpay ? "white" : pStyle.bg,
        border: `1px solid ${isRazorpay ? "#E8F0FF" : pStyle.border}`,
        borderRadius: 12,
        padding: "18px 20px",
        display: "flex",
        gap: 16,
        alignItems: "flex-start",
        ...(isRazorpay && {
          borderLeft: "4px solid #2C73FF",
          boxShadow: "0 1px 3px rgba(44,115,255,0.08)",
        }),
      }}
    >
      {/* Icon */}
      <div
        style={{
          width: 42,
          height: 42,
          borderRadius: 10,
          background: isRazorpay ? "#EFF4FF" : pStyle.border + "66",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
          color: isRazorpay ? "#2C73FF" : pStyle.badge,
        }}
      >
        {IconComponent ? <IconComponent size={20} /> : <span style={{ fontSize: 18 }}>💡</span>}
      </div>

      {/* Content */}
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6, flexWrap: "wrap" }}>
          <span style={{ fontWeight: 600, fontSize: 14, color: "#111827" }}>{rec.title}</span>
          <span
            style={{
              fontSize: 10,
              fontWeight: 600,
              color: isRazorpay ? "#2C73FF" : pStyle.badge,
              background: isRazorpay ? "#EFF4FF" : pStyle.border + "66",
              borderRadius: 99,
              padding: "1px 8px",
              textTransform: "uppercase",
              letterSpacing: "0.05em",
              flexShrink: 0,
            }}
          >
            {isRazorpay ? "Razorpay" : pStyle.label}
          </span>
        </div>
        <p style={{ fontSize: 13, color: "#6B7280", lineHeight: 1.6, marginBottom: rec.cta ? 10 : 0 }}>
          {rec.description}
        </p>
        {rec.cta && rec.cta_url && (
          <a
            href={rec.cta_url}
            target="_blank"
            rel="noopener noreferrer"
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 5,
              fontSize: 13,
              fontWeight: 600,
              color: isRazorpay ? "#2C73FF" : pStyle.badge,
              padding: "5px 12px",
              borderRadius: 6,
              border: `1px solid ${isRazorpay ? "#2C73FF" : pStyle.badge}`,
              background: isRazorpay ? "#EFF4FF" : "transparent",
              transition: "all 0.15s",
            }}
            onMouseEnter={e => {
              e.currentTarget.style.background = isRazorpay ? "#2C73FF" : pStyle.badge;
              e.currentTarget.style.color = "white";
            }}
            onMouseLeave={e => {
              e.currentTarget.style.background = isRazorpay ? "#EFF4FF" : "transparent";
              e.currentTarget.style.color = isRazorpay ? "#2C73FF" : pStyle.badge;
            }}
          >
            {rec.cta}
            <ExternalLink size={12} />
          </a>
        )}
      </div>
    </div>
  );
}
