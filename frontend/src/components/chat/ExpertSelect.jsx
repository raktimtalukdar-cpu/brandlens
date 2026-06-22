import { useState } from "react";
import { ArrowLeft, ExternalLink, Zap } from "lucide-react";

const EXPERTS = [
  {
    id: "gtm",
    avatar: "🚀",
    name: "GTM Expert",
    tagline: "Go-to-Market & Growth",
    color: "#2C73FF",
    bg: "rgba(44,115,255,0.08)",
    border: "rgba(44,115,255,0.25)",
    glowColor: "rgba(44,115,255,0.15)",
    description: "Acquisition channels, CAC optimisation, market expansion, D2C growth playbooks.",
    topics: ["Customer Acquisition", "Channel Mix", "GMV Growth", "Unit Economics"],
  },
  {
    id: "brand",
    avatar: "✨",
    name: "Brand Expert",
    tagline: "Brand Strategy & Identity",
    color: "#7C3AED",
    bg: "rgba(124,58,237,0.08)",
    border: "rgba(124,58,237,0.25)",
    glowColor: "rgba(124,58,237,0.15)",
    description: "Brand positioning, identity, social media strategy, community building for Indian audiences.",
    topics: ["Brand Positioning", "Social Media", "Content Pillars", "Community"],
  },
  {
    id: "performance",
    avatar: "📈",
    name: "Performance Expert",
    tagline: "Performance Marketing & CRO",
    color: "#059669",
    bg: "rgba(5,150,105,0.08)",
    border: "rgba(5,150,105,0.25)",
    glowColor: "rgba(5,150,105,0.15)",
    description: "ROAS, conversion rate optimisation, funnel analysis, A/B testing, paid media strategy.",
    topics: ["CRO", "Paid Ads", "Funnel Optimisation", "A/B Testing"],
  },
];

const GRADE_COLORS = {
  A: "#10B981", B: "#3B82F6", C: "#F59E0B", D: "#F97316", F: "#EF4444",
};

const CATEGORY_LABELS = {
  seo: { label: "SEO", icon: "🔍" },
  performance: { label: "Speed", icon: "⚡" },
  checkout: { label: "Checkout", icon: "💳" },
  content: { label: "Content", icon: "✍️" },
  trust: { label: "Trust", icon: "🛡️" },
  llm: { label: "AI-Ready", icon: "🤖" },
};

export default function ExpertSelect({ sessionData, onSelect, onBack }) {
  const [hovered, setHovered] = useState(null);
  const { analysis, brand, social_profiles } = sessionData;

  const socialPlatforms = Object.keys(social_profiles || {}).filter(k => !social_profiles[k]?.error);

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(160deg, #0a0a14 0%, #111128 50%, #0d0d1a 100%)",
      display: "flex",
      flexDirection: "column",
    }}>
      {/* Top nav */}
      <div style={{
        padding: "16px 28px",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        borderBottom: "1px solid rgba(255,255,255,0.06)",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div style={{
            width: 28, height: 28, borderRadius: 7,
            background: "linear-gradient(135deg, #2C73FF, #7C3AED)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <Zap size={13} color="white" fill="white" />
          </div>
          <span style={{ fontSize: 14, fontWeight: 700, color: "white" }}>BrandLens</span>
        </div>
        <button
          onClick={onBack}
          style={{
            display: "flex", alignItems: "center", gap: 6,
            background: "none", border: "none",
            color: "#4B5563", fontSize: 13, cursor: "pointer",
            padding: "6px 0",
          }}
          onMouseEnter={e => e.currentTarget.style.color = "#9CA3AF"}
          onMouseLeave={e => e.currentTarget.style.color = "#4B5563"}
        >
          <ArrowLeft size={14} /> New analysis
        </button>
      </div>

      <div style={{
        flex: 1,
        display: "grid",
        gridTemplateColumns: "320px 1fr",
        maxWidth: 1200,
        margin: "0 auto",
        width: "100%",
        padding: "40px 28px",
        gap: 40,
      }}>
        {/* Left: Score sidebar */}
        <div>
          {/* Brand card */}
          <div style={{
            background: "rgba(255,255,255,0.04)",
            border: "1px solid rgba(255,255,255,0.08)",
            borderRadius: 14,
            padding: 20,
            marginBottom: 16,
          }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 16 }}>
              <img
                src={`https://www.google.com/s2/favicons?domain=${new URL(analysis.url).hostname}&sz=32`}
                alt=""
                style={{ width: 28, height: 28, borderRadius: 6 }}
                onError={e => { e.target.style.display = "none"; }}
              />
              <div>
                <div style={{ fontSize: 14, fontWeight: 700, color: "white" }}>{brand}</div>
                <a
                  href={analysis.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{ fontSize: 11, color: "#4B5563", display: "flex", alignItems: "center", gap: 3 }}
                >
                  {analysis.url.replace(/^https?:\/\//, "").slice(0, 35)} <ExternalLink size={9} />
                </a>
              </div>
            </div>

            {/* Overall score */}
            <div style={{
              background: "rgba(255,255,255,0.04)",
              borderRadius: 10, padding: "12px 16px",
              display: "flex", alignItems: "center", justifyContent: "space-between",
              marginBottom: 12,
            }}>
              <div>
                <div style={{ fontSize: 11, color: "#4B5563", marginBottom: 2 }}>Overall Score</div>
                <div style={{ fontSize: 24, fontWeight: 800, color: GRADE_COLORS[analysis.grade] || "white" }}>
                  {analysis.overall_score}
                  <span style={{ fontSize: 13, color: "#4B5563", fontWeight: 400 }}>/{analysis.max_score}</span>
                </div>
              </div>
              <div style={{
                width: 44, height: 44,
                borderRadius: 10,
                background: (GRADE_COLORS[analysis.grade] || "#fff") + "22",
                display: "flex", alignItems: "center", justifyContent: "center",
                fontSize: 22, fontWeight: 800,
                color: GRADE_COLORS[analysis.grade] || "white",
              }}>
                {analysis.grade}
              </div>
            </div>

            {/* Category mini-scores */}
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {Object.entries(analysis.categories || {}).map(([key, cat]) => {
                const meta = CATEGORY_LABELS[key] || { label: key, icon: "📊" };
                const pct = (cat.score / cat.max) * 100;
                return (
                  <div key={key}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                      <span style={{ fontSize: 12, color: "#6B7280" }}>{meta.icon} {meta.label}</span>
                      <span style={{ fontSize: 12, color: GRADE_COLORS[cat.grade] || "#9CA3AF", fontWeight: 600 }}>
                        {cat.score}/{cat.max}
                      </span>
                    </div>
                    <div style={{ height: 4, background: "rgba(255,255,255,0.06)", borderRadius: 99, overflow: "hidden" }}>
                      <div style={{
                        height: "100%",
                        width: `${pct}%`,
                        background: GRADE_COLORS[cat.grade] || "#374151",
                        borderRadius: 99,
                        transition: "width 1s ease",
                      }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Quick stats */}
          <div style={{
            background: "rgba(255,255,255,0.03)",
            border: "1px solid rgba(255,255,255,0.06)",
            borderRadius: 12,
            padding: 16,
            display: "flex",
            flexDirection: "column",
            gap: 10,
          }}>
            {analysis.payment_gateways?.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 11, color: "#10B981" }}>✓</span>
                <span style={{ fontSize: 12, color: "#6B7280" }}>
                  Gateway: <span style={{ color: "#9CA3AF", textTransform: "capitalize" }}>
                    {analysis.payment_gateways.slice(0, 2).join(", ")}
                  </span>
                </span>
              </div>
            )}
            {analysis.aov_estimate && (
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 11, color: "#60A5FA" }}>₹</span>
                <span style={{ fontSize: 12, color: "#6B7280" }}>
                  Est. AOV: <span style={{ color: "#9CA3AF" }}>₹{analysis.aov_estimate.toLocaleString("en-IN")}</span>
                </span>
              </div>
            )}
            {analysis.traffic_estimate && (
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 11, color: "#A78BFA" }}>〜</span>
                <span style={{ fontSize: 12, color: "#6B7280" }}>
                  Traffic: <span style={{ color: "#9CA3AF" }}>{analysis.traffic_estimate}</span>
                </span>
              </div>
            )}
            {analysis.competitors?.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 11, color: "#F59E0B" }}>⚠</span>
                <span style={{ fontSize: 12, color: "#6B7280" }}>
                  Co-tech: <span style={{ color: "#9CA3AF" }}>
                    {analysis.competitors.map(c => c.display).slice(0, 2).join(", ")}
                  </span>
                </span>
              </div>
            )}
            {socialPlatforms.length > 0 && (
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 11, color: "#E1306C" }}>◎</span>
                <span style={{ fontSize: 12, color: "#6B7280" }}>
                  Social: <span style={{ color: "#9CA3AF" }}>{socialPlatforms.join(", ")}</span>
                </span>
              </div>
            )}
            {analysis.superleap?.found && (
              <div style={{
                marginTop: 4,
                background: "rgba(44,115,255,0.08)",
                border: "1px solid rgba(44,115,255,0.2)",
                borderRadius: 8,
                padding: "8px 10px",
              }}>
                <div style={{ fontSize: 10, color: "#60A5FA", fontWeight: 700, marginBottom: 4 }}>
                  ✓ RAZORPAY CUSTOMER
                </div>
                {analysis.superleap.live_product_names?.slice(0, 3).map((p, i) => (
                  <div key={i} style={{ fontSize: 10, color: "#3B82F6" }}>· {p}</div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right: Expert cards */}
        <div>
          <div style={{ marginBottom: 32 }}>
            <h2 style={{ fontSize: 26, fontWeight: 800, color: "white", marginBottom: 8 }}>
              Choose your expert
            </h2>
            <p style={{ fontSize: 14, color: "#4B5563", lineHeight: 1.6 }}>
              Your website has been analysed. Now pick the expert you want to chat with —
              they already have full context on <span style={{ color: "#9CA3AF" }}>{brand}</span>.
            </p>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {EXPERTS.map(expert => (
              <button
                key={expert.id}
                onClick={() => onSelect(expert.id)}
                onMouseEnter={() => setHovered(expert.id)}
                onMouseLeave={() => setHovered(null)}
                style={{
                  background: hovered === expert.id ? expert.bg : "rgba(255,255,255,0.03)",
                  border: `1px solid ${hovered === expert.id ? expert.border : "rgba(255,255,255,0.07)"}`,
                  borderRadius: 16,
                  padding: "24px 28px",
                  textAlign: "left",
                  cursor: "pointer",
                  transition: "all 0.2s",
                  display: "flex",
                  alignItems: "center",
                  gap: 20,
                  boxShadow: hovered === expert.id ? `0 0 40px ${expert.glowColor}` : "none",
                  transform: hovered === expert.id ? "translateX(4px)" : "translateX(0)",
                }}
              >
                <div style={{
                  width: 56, height: 56, borderRadius: 14, flexShrink: 0,
                  background: hovered === expert.id ? expert.bg : "rgba(255,255,255,0.04)",
                  border: `1px solid ${hovered === expert.id ? expert.border : "rgba(255,255,255,0.08)"}`,
                  display: "flex", alignItems: "center", justifyContent: "center",
                  fontSize: 28,
                  transition: "all 0.2s",
                }}>
                  {expert.avatar}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 4 }}>
                    <span style={{ fontSize: 18, fontWeight: 700, color: "white" }}>{expert.name}</span>
                    <span style={{
                      fontSize: 11, fontWeight: 600,
                      color: expert.color,
                      background: expert.bg,
                      border: `1px solid ${expert.border}`,
                      borderRadius: 99, padding: "2px 10px",
                    }}>
                      {expert.tagline}
                    </span>
                  </div>
                  <p style={{ fontSize: 13, color: "#6B7280", margin: 0, lineHeight: 1.6 }}>
                    {expert.description}
                  </p>
                  <div style={{ display: "flex", gap: 6, marginTop: 10, flexWrap: "wrap" }}>
                    {expert.topics.map(t => (
                      <span key={t} style={{
                        fontSize: 11, color: "#374151",
                        background: "rgba(255,255,255,0.04)",
                        border: "1px solid rgba(255,255,255,0.07)",
                        borderRadius: 99, padding: "2px 10px",
                      }}>
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
                <div style={{
                  color: hovered === expert.id ? expert.color : "#374151",
                  transition: "color 0.2s, transform 0.2s",
                  transform: hovered === expert.id ? "translateX(4px)" : "none",
                  fontSize: 20,
                }}>
                  →
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
