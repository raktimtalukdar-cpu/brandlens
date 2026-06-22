import { useEffect, useState } from "react";

const CATEGORY_META = {
  seo: { label: "SEO", icon: "🔍", color: "#8B5CF6" },
  performance: { label: "Performance", icon: "⚡", color: "#3B82F6" },
  checkout: { label: "Checkout & Payments", icon: "💳", color: "#10B981" },
  content: { label: "Content Quality", icon: "✍️", color: "#F59E0B" },
  trust: { label: "Trust & Credibility", icon: "🛡️", color: "#EF4444" },
  llm: { label: "AI Discoverability", icon: "🤖", color: "#06B6D4" },
};

const GRADE_COLORS = {
  A: "#10B981", B: "#3B82F6", C: "#F59E0B", D: "#F97316", F: "#EF4444",
};

export default function CategoryCard({ categoryKey, data }) {
  const meta = CATEGORY_META[categoryKey] || { label: categoryKey, icon: "📊", color: "#6B7280" };
  const pct = (data.score / data.max) * 100;
  const gradeColor = GRADE_COLORS[data.grade] || "#9CA3AF";
  const [bar, setBar] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => setBar(pct), 100);
    return () => clearTimeout(timer);
  }, [pct]);

  const details = data.details || {};

  const getDetailHighlights = () => {
    switch (categoryKey) {
      case "seo":
        return [
          { label: "Title", ok: !!details.title },
          { label: "Meta Description", ok: !!details.meta_description },
          { label: "Schema Markup", ok: (details.schema_count || 0) > 0 },
          { label: "H1 Tag", ok: details.h1_count === 1 },
        ];
      case "performance":
        if (details.source === "pagespeed") {
          return [
            { label: `LCP ${details.lcp_seconds != null ? details.lcp_seconds + "s" : "N/A"}`, ok: (details.lcp_seconds || 99) <= 2.5 },
            { label: `CLS ${details.cls_value != null ? details.cls_value : "N/A"}`, ok: (details.cls_value || 99) <= 0.1 },
            { label: `TTI ${details.tti_seconds != null ? details.tti_seconds + "s" : "N/A"}`, ok: (details.tti_seconds || 99) <= 3.8 },
            { label: "PageSpeed API", ok: true },
          ];
        }
        return [
          { label: `TTFB ${details.ttfb_seconds != null ? details.ttfb_seconds + "s" : "N/A"}`, ok: (details.ttfb_seconds || 99) <= 1.0 },
          { label: `${details.external_scripts ?? "?"} scripts`, ok: (details.external_scripts ?? 99) <= 8 },
          { label: details.compression_enabled ? "Compression ON" : "No compression", ok: !!details.compression_enabled },
          { label: details.cdn_name || (details.cdn_detected ? "CDN active" : "No CDN"), ok: !!details.cdn_detected },
        ];
      case "checkout": {
        const gateways = details.gateways_detected || [];
        const competitors = details.competitors || [];
        return [
          { label: "HTTPS", ok: details.is_https },
          { label: gateways.length > 0 ? `${gateways.slice(0,2).join(" + ")}` : "No Gateway", ok: gateways.length > 0 },
          { label: "UPI Payments", ok: details.has_upi },
          { label: competitors.length > 0 ? `⚠ ${competitors.map(c=>c.display).slice(0,2).join(", ")}` : "No Competitors", ok: competitors.length === 0 },
        ];
      }
      case "content":
        return [
          { label: "Readability", ok: (details.readability_score || 0) >= 5 },
          { label: "Product Descriptions", ok: (details.product_description_score || 0) >= 5 },
          { label: "Policy Copy", ok: (details.policy_score || 0) >= 4 },
          { label: details.source === "claude" ? "AI Scored" : "Heuristic", ok: details.source === "claude" },
        ];
      case "trust":
        return [
          { label: "Privacy Policy", ok: details.has_privacy_policy },
          { label: "Return Policy", ok: details.has_return_policy },
          { label: "Contact Info", ok: details.contact_score > 0 },
          { label: "Reviews / Social Proof", ok: details.has_reviews },
        ];
      case "llm":
        return [
          { label: "Product Schema", ok: details.has_product_schema },
          { label: "Brand / Org Schema", ok: details.has_org_schema },
          { label: "FAQ Section", ok: details.has_faq },
          { label: details.source === "azure_claude" ? "AI Scored" : "Heuristic", ok: details.source === "azure_claude" },
        ];
      default:
        return [];
    }
  };

  const highlights = getDetailHighlights();

  return (
    <div
      style={{
        background: "white",
        borderRadius: 12,
        padding: "20px 24px",
        boxShadow: "0 1px 3px rgba(0,0,0,0.08)",
        border: "1px solid #E5E7EB",
        display: "flex",
        flexDirection: "column",
        gap: 16,
      }}
    >
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span style={{ fontSize: 22 }}>{meta.icon}</span>
          <div>
            <div style={{ fontWeight: 600, fontSize: 15, color: "#111827" }}>{meta.label}</div>
            <div style={{ fontSize: 12, color: "#9CA3AF" }}>{data.score} / {data.max} pts</div>
          </div>
        </div>
        <span
          style={{
            fontSize: 18,
            fontWeight: 800,
            color: gradeColor,
            background: gradeColor + "18",
            borderRadius: 8,
            width: 40,
            height: 40,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          {data.grade}
        </span>
      </div>

      {/* Progress bar */}
      <div style={{ background: "#F3F4F6", borderRadius: 99, height: 8, overflow: "hidden" }}>
        <div
          style={{
            height: "100%",
            width: `${bar}%`,
            background: `linear-gradient(90deg, ${meta.color}, ${meta.color}cc)`,
            borderRadius: 99,
            transition: "width 1s cubic-bezier(0.34, 1.56, 0.64, 1)",
          }}
        />
      </div>

      {/* Checklist */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "6px 8px" }}>
        {highlights.map((h, i) => (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 12 }}>
            <span style={{ color: h.ok ? "#10B981" : "#D1D5DB", fontSize: 14, flexShrink: 0 }}>
              {h.ok ? "✓" : "✗"}
            </span>
            <span style={{ color: h.ok ? "#374151" : "#9CA3AF" }}>{h.label}</span>
          </div>
        ))}
      </div>

      {/* Claude summary if available */}
      {categoryKey === "llm" && details.ai_summary && details.source === "azure_claude" && (
        <div style={{
          fontSize: 12, color: "#6B7280", background: "#F0FDFE", borderRadius: 8,
          padding: "8px 12px", borderLeft: "3px solid #06B6D4", fontStyle: "italic",
        }}>
          {details.ai_summary}
        </div>
      )}
      {categoryKey === "content" && details.summary && details.source === "azure_claude" && (
        <div style={{
          fontSize: 12, color: "#6B7280", background: "#F9FAFB", borderRadius: 8,
          padding: "8px 12px", borderLeft: "3px solid #F59E0B", fontStyle: "italic",
        }}>
          {details.summary}
        </div>
      )}
    </div>
  );
}
