import { useState } from "react";
import { Globe, Instagram, Youtube, AlertCircle, ArrowRight, Zap } from "lucide-react";

export default function AnalysisPage({ onAnalyze, error }) {
  const [url, setUrl] = useState("");
  const [instagram, setInstagram] = useState("");
  const [youtube, setYoutube] = useState("");
  const [showSocial, setShowSocial] = useState(false);

  const handleSubmit = (e) => {
    e?.preventDefault();
    if (!url.trim()) return;
    onAnalyze({ url: url.trim(), instagram: instagram.trim(), youtube: youtube.trim() });
  };

  const examples = ["bewakoof.com", "mamaearth.in", "nykaa.com", "mCaffeine.in"];

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(160deg, #0a0a14 0%, #111128 40%, #0d1117 100%)",
      display: "flex",
      flexDirection: "column",
    }}>
      {/* Top nav */}
      <div style={{
        padding: "20px 32px",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        borderBottom: "1px solid rgba(255,255,255,0.05)",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div style={{
            width: 32, height: 32, borderRadius: 8,
            background: "linear-gradient(135deg, #2C73FF, #7C3AED)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <Zap size={16} color="white" fill="white" />
          </div>
          <span style={{ fontSize: 15, fontWeight: 700, color: "white" }}>BrandLens</span>
          <span style={{
            fontSize: 10, fontWeight: 600, color: "#60A5FA",
            background: "rgba(44,115,255,0.15)", border: "1px solid rgba(44,115,255,0.3)",
            borderRadius: 99, padding: "2px 8px", letterSpacing: "0.05em",
          }}>
            by Razorpay
          </span>
        </div>
      </div>

      {/* Hero */}
      <div style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "48px 24px",
        textAlign: "center",
      }}>
        {/* Gradient orbs */}
        <div style={{
          position: "fixed", top: "20%", left: "10%",
          width: 400, height: 400, borderRadius: "50%",
          background: "radial-gradient(circle, rgba(44,115,255,0.08) 0%, transparent 70%)",
          pointerEvents: "none",
        }} />
        <div style={{
          position: "fixed", bottom: "20%", right: "10%",
          width: 300, height: 300, borderRadius: "50%",
          background: "radial-gradient(circle, rgba(124,58,237,0.08) 0%, transparent 70%)",
          pointerEvents: "none",
        }} />

        <div style={{ position: "relative", maxWidth: 720, width: "100%" }}>
          {/* Tag */}
          <div style={{
            display: "inline-flex", alignItems: "center", gap: 6,
            background: "rgba(44,115,255,0.12)", border: "1px solid rgba(44,115,255,0.25)",
            borderRadius: 99, padding: "5px 14px", marginBottom: 28,
          }}>
            <span style={{ fontSize: 11, color: "#60A5FA", fontWeight: 600, letterSpacing: "0.06em" }}>
              AI-POWERED D2C BRAND ADVISOR
            </span>
          </div>

          <h1 style={{
            fontSize: "clamp(32px, 5vw, 58px)",
            fontWeight: 800,
            color: "white",
            lineHeight: 1.1,
            marginBottom: 20,
            letterSpacing: "-0.03em",
          }}>
            Chat with an expert{" "}
            <span style={{
              background: "linear-gradient(90deg, #2C73FF, #7C3AED)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}>
              about your brand
            </span>
          </h1>

          <p style={{
            fontSize: 18,
            color: "#6B7280",
            lineHeight: 1.7,
            marginBottom: 48,
            maxWidth: 520,
            margin: "0 auto 48px",
          }}>
            Enter your website URL. We'll analyse it in seconds, then connect you
            with a GTM, Brand, or Performance Marketing expert.
          </p>

          {/* Form */}
          <form onSubmit={handleSubmit} style={{ maxWidth: 600, margin: "0 auto" }}>
            {/* URL input */}
            <div style={{
              display: "flex",
              background: "rgba(255,255,255,0.04)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: 14,
              overflow: "hidden",
              marginBottom: 12,
              transition: "border-color 0.2s",
            }}
              onFocus={() => {}}
            >
              <div style={{
                padding: "0 16px",
                display: "flex", alignItems: "center",
                borderRight: "1px solid rgba(255,255,255,0.08)",
              }}>
                <Globe size={18} color="#4B5563" />
              </div>
              <input
                type="text"
                value={url}
                onChange={e => setUrl(e.target.value)}
                placeholder="bewakoof.com or https://mamaearth.in"
                style={{
                  flex: 1,
                  padding: "18px 16px",
                  background: "transparent",
                  border: "none",
                  outline: "none",
                  fontSize: 16,
                  color: "white",
                  fontFamily: "inherit",
                }}
              />
              <button
                type="submit"
                disabled={!url.trim()}
                style={{
                  padding: "0 28px",
                  background: url.trim()
                    ? "linear-gradient(135deg, #2C73FF, #1a55d4)"
                    : "rgba(255,255,255,0.06)",
                  border: "none",
                  color: url.trim() ? "white" : "#4B5563",
                  fontSize: 14,
                  fontWeight: 600,
                  cursor: url.trim() ? "pointer" : "not-allowed",
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  whiteSpace: "nowrap",
                  transition: "background 0.2s",
                  borderLeft: "1px solid rgba(255,255,255,0.08)",
                }}
              >
                Analyse <ArrowRight size={15} />
              </button>
            </div>

            {/* Social toggle */}
            <button
              type="button"
              onClick={() => setShowSocial(!showSocial)}
              style={{
                background: "none", border: "none",
                color: "#4B5563", fontSize: 13, cursor: "pointer",
                padding: "4px 0", marginBottom: 8,
                display: "flex", alignItems: "center", gap: 6,
                transition: "color 0.2s",
              }}
              onMouseEnter={e => e.currentTarget.style.color = "#9CA3AF"}
              onMouseLeave={e => e.currentTarget.style.color = "#4B5563"}
            >
              {showSocial ? "▾" : "▸"} Add social handles for richer brand context (optional)
            </button>

            {/* Social inputs */}
            {showSocial && (
              <div style={{
                display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10,
                marginBottom: 16,
                animation: "fadeIn 0.2s ease",
              }}>
                <div style={{
                  display: "flex",
                  background: "rgba(255,255,255,0.04)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  borderRadius: 10,
                  overflow: "hidden",
                }}>
                  <div style={{ padding: "0 12px", display: "flex", alignItems: "center" }}>
                    <Instagram size={15} color="#E1306C" />
                  </div>
                  <input
                    type="text"
                    value={instagram}
                    onChange={e => setInstagram(e.target.value)}
                    placeholder="@bewakoof"
                    style={{
                      flex: 1, padding: "12px 12px 12px 0",
                      background: "transparent", border: "none", outline: "none",
                      fontSize: 14, color: "white", fontFamily: "inherit",
                    }}
                  />
                </div>
                <div style={{
                  display: "flex",
                  background: "rgba(255,255,255,0.04)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  borderRadius: 10,
                  overflow: "hidden",
                }}>
                  <div style={{ padding: "0 12px", display: "flex", alignItems: "center" }}>
                    <Youtube size={15} color="#FF0000" />
                  </div>
                  <input
                    type="text"
                    value={youtube}
                    onChange={e => setYoutube(e.target.value)}
                    placeholder="@bewakoof"
                    style={{
                      flex: 1, padding: "12px 12px 12px 0",
                      background: "transparent", border: "none", outline: "none",
                      fontSize: 14, color: "white", fontFamily: "inherit",
                    }}
                  />
                </div>
              </div>
            )}

            {/* Error */}
            {error && (
              <div style={{
                display: "flex", gap: 10, alignItems: "flex-start",
                background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.3)",
                borderRadius: 10, padding: "12px 16px", marginTop: 12, textAlign: "left",
              }}>
                <AlertCircle size={16} color="#EF4444" style={{ flexShrink: 0, marginTop: 1 }} />
                <span style={{ fontSize: 13, color: "#FCA5A5" }}>{error}</span>
              </div>
            )}
          </form>

          {/* Examples */}
          <div style={{ marginTop: 24, display: "flex", gap: 8, justifyContent: "center", flexWrap: "wrap" }}>
            <span style={{ fontSize: 12, color: "#374151", paddingTop: 4 }}>Try:</span>
            {examples.map(ex => (
              <button
                key={ex}
                onClick={() => setUrl(ex)}
                style={{
                  background: "rgba(255,255,255,0.05)",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: 99,
                  padding: "4px 14px",
                  fontSize: 12,
                  color: "#9CA3AF",
                  cursor: "pointer",
                  transition: "all 0.15s",
                }}
                onMouseEnter={e => { e.currentTarget.style.background = "rgba(255,255,255,0.1)"; e.currentTarget.style.color = "white"; }}
                onMouseLeave={e => { e.currentTarget.style.background = "rgba(255,255,255,0.05)"; e.currentTarget.style.color = "#9CA3AF"; }}
              >
                {ex}
              </button>
            ))}
          </div>
        </div>

        {/* Feature pills */}
        <div style={{
          display: "flex", gap: 12, flexWrap: "wrap",
          justifyContent: "center", marginTop: 64,
        }}>
          {[
            { emoji: "🚀", label: "GTM Strategy" },
            { emoji: "✨", label: "Brand Positioning" },
            { emoji: "📈", label: "Performance Marketing" },
            { emoji: "💳", label: "Payment Optimisation" },
            { emoji: "🔍", label: "SEO Analysis" },
            { emoji: "⚡", label: "Site Performance" },
          ].map((f, i) => (
            <div key={i} style={{
              display: "flex", alignItems: "center", gap: 6,
              background: "rgba(255,255,255,0.04)",
              border: "1px solid rgba(255,255,255,0.07)",
              borderRadius: 99, padding: "6px 14px",
              fontSize: 12, color: "#6B7280",
            }}>
              <span>{f.emoji}</span>
              <span>{f.label}</span>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        @keyframes fadeIn { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; transform: translateY(0); } }
      `}</style>
    </div>
  );
}
