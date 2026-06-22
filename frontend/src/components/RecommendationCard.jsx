import { useState } from "react";
import {
  CreditCard, RefreshCw, Banknote, ShieldCheck, Zap,
  Smartphone, Globe, Landmark, Repeat, Search, Lock,
  Gauge, Star, RotateCcw, FileText, BarChart2, Share2,
  ExternalLink, Brain, Copy, Check, ChevronDown, ChevronUp,
} from "lucide-react";

const ICONS = {
  CreditCard, RefreshCw, Banknote, ShieldCheck, Zap,
  Smartphone, Globe, Landmark, Repeat, Search, Lock,
  Gauge, Star, RotateCcw, FileText, BarChart2, Share2, Brain,
};

const PRIORITY_COLORS = {
  critical: { bg: "#FEF2F2", border: "#FECACA", badge: "#EF4444", text: "CRITICAL" },
  high:     { bg: "#FFF7ED", border: "#FED7AA", badge: "#F97316", text: "HIGH" },
  medium:   { bg: "#FEFCE8", border: "#FEF08A", badge: "#EAB308", text: "MEDIUM" },
  low:      { bg: "#F0FDF4", border: "#BBF7D0", badge: "#22C55E", text: "LOW" },
};

export default function RecommendationCard({ rec, isRazorpay }) {
  const [copied, setCopied] = useState(false);
  const [expanded, setExpanded] = useState(false);

  const colors = PRIORITY_COLORS[rec.priority] || PRIORITY_COLORS.low;
  const Icon = ICONS[rec.icon] || (isRazorpay ? CreditCard : Search);
  const hasSteps = rec.steps && rec.steps.length > 0;
  const hasCode  = !!rec.code_snippet;
  const hasExtra = hasSteps || hasCode;

  const handleCopy = () => {
    navigator.clipboard.writeText(rec.code_snippet || "");
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div style={{
      border: `1px solid ${isRazorpay ? "#C7D7FD" : colors.border}`,
      borderLeft: `4px solid ${isRazorpay ? "#2C73FF" : colors.badge}`,
      borderRadius: 12,
      background: isRazorpay ? "#F8FAFF" : "#FFFFFF",
      overflow: "hidden",
      transition: "box-shadow 0.2s",
    }}>
      {/* ── Header ── */}
      <div style={{ padding: "16px 16px 12px" }}>
        <div style={{ display: "flex", alignItems: "flex-start", gap: 12 }}>
          <div style={{
            width: 36, height: 36, borderRadius: 8, flexShrink: 0,
            background: isRazorpay ? "#EFF4FF" : colors.bg,
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <Icon size={18} color={isRazorpay ? "#2C73FF" : colors.badge} />
          </div>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <span style={{ fontWeight: 700, fontSize: 14, color: "#111827" }}>
                {rec.title}
              </span>
              {isRazorpay && (
                <span style={{
                  fontSize: 9, fontWeight: 700, background: "#2C73FF", color: "#fff",
                  borderRadius: 99, padding: "2px 7px", letterSpacing: "0.05em",
                }}>
                  RAZORPAY
                </span>
              )}
              <span style={{
                fontSize: 9, fontWeight: 700, background: colors.badge, color: "#fff",
                borderRadius: 99, padding: "2px 7px", letterSpacing: "0.05em",
              }}>
                {colors.text}
              </span>
            </div>
            <p style={{ margin: "6px 0 0", fontSize: 13, color: "#4B5563", lineHeight: 1.5 }}>
              {rec.description}
            </p>
          </div>
        </div>

        {/* ── Action row ── */}
        <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 12, flexWrap: "wrap" }}>
          {rec.cta_url && (
            <a
              href={rec.cta_url}
              target="_blank"
              rel="noopener noreferrer"
              style={{
                display: "inline-flex", alignItems: "center", gap: 5,
                fontSize: 12, fontWeight: 600,
                color: isRazorpay ? "#2C73FF" : colors.badge,
                border: `1px solid ${isRazorpay ? "#93C5FD" : colors.badge}`,
                borderRadius: 6, padding: "5px 12px",
                textDecoration: "none", background: "white",
              }}
            >
              {rec.cta} <ExternalLink size={11} />
            </a>
          )}
          {hasExtra && (
            <button
              onClick={() => setExpanded(!expanded)}
              style={{
                display: "inline-flex", alignItems: "center", gap: 4,
                fontSize: 12, fontWeight: 500, color: "#6B7280",
                border: "1px solid #E5E7EB", borderRadius: 6,
                padding: "5px 12px", background: "white", cursor: "pointer",
              }}
            >
              {expanded ? "Hide" : "How to implement"}
              {expanded ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
            </button>
          )}
        </div>
      </div>

      {/* ── Expandable: Steps + Code ── */}
      {hasExtra && expanded && (
        <div style={{ borderTop: "1px solid #F3F4F6", background: "#FAFAFA" }}>

          {/* Numbered steps */}
          {hasSteps && (
            <div style={{ padding: "14px 16px", borderBottom: hasCode ? "1px solid #F3F4F6" : "none" }}>
              <div style={{ fontSize: 11, fontWeight: 700, color: "#9CA3AF", textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 10 }}>
                Implementation Steps
              </div>
              <ol style={{ margin: 0, padding: "0 0 0 18px", display: "flex", flexDirection: "column", gap: 8 }}>
                {rec.steps.map((step, i) => (
                  <li key={i} style={{ fontSize: 13, color: "#374151", lineHeight: 1.5, paddingLeft: 4 }}>
                    {step}
                  </li>
                ))}
              </ol>
            </div>
          )}

          {/* Code snippet */}
          {hasCode && (
            <div style={{ padding: "14px 16px" }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
                <span style={{ fontSize: 11, fontWeight: 700, color: "#9CA3AF", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                  Copy-Paste Code {rec.code_language ? `(${rec.code_language})` : ""}
                </span>
                <button
                  onClick={handleCopy}
                  style={{
                    display: "inline-flex", alignItems: "center", gap: 5,
                    fontSize: 11, fontWeight: 600,
                    color: copied ? "#16A34A" : "#6B7280",
                    background: copied ? "#F0FDF4" : "#F3F4F6",
                    border: `1px solid ${copied ? "#BBF7D0" : "#E5E7EB"}`,
                    borderRadius: 6, padding: "4px 10px", cursor: "pointer",
                  }}
                >
                  {copied ? <Check size={11} /> : <Copy size={11} />}
                  {copied ? "Copied!" : "Copy"}
                </button>
              </div>
              <pre style={{
                margin: 0, padding: "12px 14px",
                background: "#1E1E2E",
                borderRadius: 8,
                fontSize: 11,
                lineHeight: 1.7,
                color: "#CDD6F4",
                overflowX: "auto",
                whiteSpace: "pre-wrap",
                wordBreak: "break-word",
                maxHeight: 320,
                overflowY: "auto",
                fontFamily: "'Fira Code', 'Cascadia Code', 'Consolas', monospace",
              }}>
                <code>{rec.code_snippet}</code>
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
