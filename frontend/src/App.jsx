import { useState, useRef } from "react";
import axios from "axios";
import { Search, AlertCircle, Globe, TrendingUp, ExternalLink } from "lucide-react";
import ScoreGauge from "./components/ScoreGauge";
import CategoryCard from "./components/CategoryCard";
import RecommendationCard from "./components/RecommendationCard";

const LOADING_STEPS = [
  { label: "Fetching website content…", duration: 1200 },
  { label: "Analyzing SEO signals…", duration: 1000 },
  { label: "Checking performance metrics…", duration: 2500 },
  { label: "Detecting payment gateways…", duration: 800 },
  { label: "Scoring content quality with AI…", duration: 1500 },
  { label: "Building recommendations…", duration: 600 },
];

const GRADE_LABELS = {
  A: "Excellent", B: "Good", C: "Needs Work", D: "Poor", F: "Critical Issues",
};

const CATEGORY_ORDER = ["seo", "performance", "checkout", "content", "trust", "llm"];

export default function App() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingStep, setLoadingStep] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const resultsRef = useRef(null);

  const runLoadingAnimation = () => {
    let i = 0;
    const next = () => {
      if (i < LOADING_STEPS.length - 1) {
        i++;
        setLoadingStep(i);
        setTimeout(next, LOADING_STEPS[i].duration);
      }
    };
    setTimeout(next, LOADING_STEPS[0].duration);
  };

  const handleAnalyze = async (e) => {
    e?.preventDefault();
    const trimmed = url.trim();
    if (!trimmed) return;

    setLoading(true);
    setLoadingStep(0);
    setResult(null);
    setError("");
    runLoadingAnimation();

    try {
      const { data } = await axios.post("/api/analyze", { url: trimmed });
      setResult(data);
      setTimeout(() => resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 100);
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || "Analysis failed";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleAnalyze();
  };

  return (
    <div style={{ minHeight: "100vh", background: "#F9FAFB" }}>
      {/* Hero Header */}
      <div
        style={{
          background: "linear-gradient(135deg, #1C1C2E 0%, #2d2d42 50%, #1a1a30 100%)",
          padding: "60px 24px 80px",
          textAlign: "center",
          position: "relative",
          overflow: "hidden",
        }}
      >
        {/* Background decoration */}
        <div style={{
          position: "absolute", inset: 0, overflow: "hidden", pointerEvents: "none",
        }}>
          {[...Array(6)].map((_, i) => (
            <div key={i} style={{
              position: "absolute",
              width: 200 + i * 80,
              height: 200 + i * 80,
              borderRadius: "50%",
              border: "1px solid rgba(44,115,255,0.08)",
              top: "50%",
              left: "50%",
              transform: "translate(-50%, -50%)",
            }} />
          ))}
        </div>

        <div style={{ position: "relative" }}>
          {/* Razorpay badge */}
          <div style={{
            display: "inline-flex", alignItems: "center", gap: 8,
            background: "rgba(44,115,255,0.15)", border: "1px solid rgba(44,115,255,0.3)",
            borderRadius: 99, padding: "6px 16px", marginBottom: 24,
          }}>
            <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#2C73FF" }} />
            <span style={{ fontSize: 12, color: "#93C5FD", fontWeight: 500, letterSpacing: "0.05em" }}>
              POWERED BY RAZORPAY
            </span>
          </div>

          <h1 style={{
            fontSize: "clamp(28px, 5vw, 52px)",
            fontWeight: 800,
            color: "white",
            lineHeight: 1.15,
            marginBottom: 16,
            letterSpacing: "-0.02em",
          }}>
            Website Checkout{" "}
            <span style={{
              background: "linear-gradient(135deg, #2C73FF, #7C3AED)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}>
              Score
            </span>
          </h1>

          <p style={{
            fontSize: 18,
            color: "#9CA3AF",
            maxWidth: 560,
            margin: "0 auto 40px",
            lineHeight: 1.7,
          }}>
            Instantly analyze any website's SEO, performance, checkout readiness,
            and get tailored Razorpay product recommendations.
          </p>

          {/* URL Input */}
          <form onSubmit={handleAnalyze} style={{ maxWidth: 620, margin: "0 auto" }}>
            <div style={{ display: "flex", gap: 0, borderRadius: 12, overflow: "hidden", boxShadow: "0 4px 24px rgba(0,0,0,0.3)" }}>
              <div style={{ position: "relative", flex: 1 }}>
                <Globe
                  size={18}
                  style={{
                    position: "absolute", left: 16, top: "50%", transform: "translateY(-50%)",
                    color: "#9CA3AF", pointerEvents: "none",
                  }}
                />
                <input
                  type="text"
                  value={url}
                  onChange={e => setUrl(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="bewakoof.com or https://mamaearth.in"
                  disabled={loading}
                  style={{
                    width: "100%",
                    padding: "16px 16px 16px 46px",
                    fontSize: 15,
                    border: "none",
                    outline: "none",
                    background: "white",
                    color: "#111827",
                    fontFamily: "inherit",
                  }}
                />
              </div>
              <button
                type="submit"
                disabled={loading || !url.trim()}
                style={{
                  padding: "16px 28px",
                  background: loading ? "#6B7280" : "linear-gradient(135deg, #2C73FF, #1a55d4)",
                  color: "white",
                  border: "none",
                  fontSize: 15,
                  fontWeight: 600,
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  cursor: loading ? "not-allowed" : "pointer",
                  whiteSpace: "nowrap",
                  transition: "opacity 0.15s",
                }}
              >
                {loading ? (
                  <>
                    <LoadingSpinner size={16} />
                    Analyzing…
                  </>
                ) : (
                  <>
                    <Search size={16} />
                    Analyze
                  </>
                )}
              </button>
            </div>
          </form>

          {/* Quick examples */}
          <div style={{ marginTop: 16, display: "flex", gap: 8, justifyContent: "center", flexWrap: "wrap" }}>
            {["bewakoof.com", "mamaearth.in", "nykaa.com"].map(example => (
              <button
                key={example}
                onClick={() => { setUrl(example); }}
                style={{
                  background: "rgba(255,255,255,0.07)",
                  border: "1px solid rgba(255,255,255,0.15)",
                  borderRadius: 99,
                  padding: "5px 14px",
                  fontSize: 12,
                  color: "#D1D5DB",
                  cursor: "pointer",
                  transition: "all 0.15s",
                }}
                onMouseEnter={e => { e.currentTarget.style.background = "rgba(255,255,255,0.12)"; }}
                onMouseLeave={e => { e.currentTarget.style.background = "rgba(255,255,255,0.07)"; }}
              >
                Try {example}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Loading State */}
      {loading && (
        <div style={{ maxWidth: 600, margin: "48px auto", padding: "0 24px", textAlign: "center" }}>
          <div style={{
            background: "white",
            borderRadius: 16,
            padding: 40,
            boxShadow: "0 4px 24px rgba(0,0,0,0.08)",
          }}>
            <div style={{ marginBottom: 24 }}>
              <LoadingSpinner size={40} color="#2C73FF" />
            </div>
            <div style={{ fontSize: 16, fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              {LOADING_STEPS[loadingStep]?.label}
            </div>
            <div style={{ fontSize: 13, color: "#9CA3AF", marginBottom: 24 }}>
              Step {loadingStep + 1} of {LOADING_STEPS.length}
            </div>
            {/* Step dots */}
            <div style={{ display: "flex", gap: 6, justifyContent: "center" }}>
              {LOADING_STEPS.map((_, i) => (
                <div key={i} style={{
                  width: i === loadingStep ? 24 : 8,
                  height: 8,
                  borderRadius: 99,
                  background: i <= loadingStep ? "#2C73FF" : "#E5E7EB",
                  transition: "all 0.3s",
                }} />
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Error State */}
      {error && !loading && (
        <div style={{ maxWidth: 600, margin: "48px auto", padding: "0 24px" }}>
          <div style={{
            background: "#FEF2F2",
            border: "1px solid #FECACA",
            borderRadius: 12,
            padding: "20px 24px",
            display: "flex",
            gap: 12,
            alignItems: "flex-start",
          }}>
            <AlertCircle size={20} color="#EF4444" style={{ flexShrink: 0, marginTop: 2 }} />
            <div>
              <div style={{ fontWeight: 600, color: "#991B1B", marginBottom: 4 }}>Analysis Failed</div>
              <div style={{ fontSize: 13, color: "#B91C1C" }}>{error}</div>
            </div>
          </div>
        </div>
      )}

      {/* Results */}
      {result && !loading && (
        <div ref={resultsRef} style={{ maxWidth: 1100, margin: "0 auto", padding: "48px 24px 80px" }}>
          {/* Site meta */}
          <div style={{ marginBottom: 32, display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
            <img
              src={`https://www.google.com/s2/favicons?domain=${new URL(result.url).hostname}&sz=32`}
              alt=""
              style={{ width: 24, height: 24, borderRadius: 4 }}
              onError={e => { e.target.style.display = "none"; }}
            />
            <div>
              <div style={{ fontSize: 18, fontWeight: 700, color: "#111827" }}>
                {result.meta?.title || new URL(result.url).hostname}
              </div>
              <a
                href={result.url}
                target="_blank"
                rel="noopener noreferrer"
                style={{ fontSize: 13, color: "#9CA3AF", display: "flex", alignItems: "center", gap: 4 }}
              >
                {result.url} <ExternalLink size={11} />
              </a>
            </div>
          </div>

          {/* Overall Score + Categories Grid */}
          <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 24, marginBottom: 32, alignItems: "start" }}>
            {/* Overall Score Card */}
            <div style={{
              background: "white",
              borderRadius: 16,
              padding: "32px 24px",
              boxShadow: "0 1px 3px rgba(0,0,0,0.08)",
              border: "1px solid #E5E7EB",
              textAlign: "center",
            }}>
              <div style={{ fontSize: 13, fontWeight: 600, color: "#9CA3AF", letterSpacing: "0.05em", textTransform: "uppercase", marginBottom: 20 }}>
                Overall Score
              </div>
              <div style={{ display: "flex", justifyContent: "center", marginBottom: 16 }}>
                <ScoreGauge score={result.overall_score} max={result.max_score || 120} grade={result.grade} size={180} />
              </div>
              <div style={{ fontSize: 20, fontWeight: 700, color: "#111827" }}>
                {GRADE_LABELS[result.grade]}
              </div>
              {result.payment_gateways?.length > 0 && (
                <div style={{ marginTop: 16, display: "flex", gap: 6, justifyContent: "center", flexWrap: "wrap" }}>
                  {result.payment_gateways.map(gw => (
                    <span key={gw} style={{
                      fontSize: 11,
                      background: "#ECFDF5",
                      color: "#065F46",
                      border: "1px solid #A7F3D0",
                      borderRadius: 99,
                      padding: "2px 10px",
                      fontWeight: 500,
                      textTransform: "capitalize",
                    }}>
                      ✓ {gw}
                    </span>
                  ))}
                </div>
              )}
              {result.aov_estimate && (
                <div style={{ marginTop: 12, fontSize: 12, color: "#6B7280", background: "#F9FAFB", borderRadius: 8, padding: "6px 12px" }}>
                  Est. AOV: ₹{result.aov_estimate.toLocaleString("en-IN")}
                </div>
              )}
              <div style={{ marginTop: 8, fontSize: 12, color: "#6B7280", background: "#F9FAFB", borderRadius: 8, padding: "6px 12px" }}>
                Traffic: {result.traffic_estimate}
              </div>
              {result.superleap?.found && (
                <div style={{
                  marginTop: 10,
                  background: "#EFF4FF",
                  border: "1px solid #C7D7FD",
                  borderRadius: 8,
                  padding: "8px 12px",
                  textAlign: "left",
                }}>
                  <div style={{ fontSize: 10, fontWeight: 700, color: "#2C73FF", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 4 }}>
                    ✓ Found in Superleap
                  </div>
                  {result.superleap.account_name && (
                    <div style={{ fontSize: 12, fontWeight: 600, color: "#1e3a8a", marginBottom: 4 }}>{result.superleap.account_name}</div>
                  )}
                  {result.superleap.l30d_gmv > 0 && (
                    <div style={{ fontSize: 11, color: "#3730a3" }}>L30D GMV: ₹{Math.round(result.superleap.l30d_gmv).toLocaleString("en-IN")}</div>
                  )}
                  {result.superleap.live_product_names?.length > 0 && (
                    <div style={{ marginTop: 6, display: "flex", flexWrap: "wrap", gap: 4 }}>
                      {result.superleap.live_product_names.map((p, i) => (
                        <span key={i} style={{ fontSize: 10, background: "#DBEAFE", color: "#1e40af", borderRadius: 99, padding: "1px 8px", fontWeight: 500 }}>
                          {p}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Category Cards Grid — 3 cols for 6 categories */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16 }}>
              {CATEGORY_ORDER.map(key => (
                result.categories[key] && (
                  <CategoryCard key={key} categoryKey={key} data={result.categories[key]} />
                )
              ))}
            </div>
          </div>

          {/* Recommendations */}
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
            {/* Razorpay Recommendations */}
            {result.razorpay_recommendations?.length > 0 && (
              <div>
                <div style={{
                  display: "flex", alignItems: "center", gap: 10, marginBottom: 16,
                }}>
                  <div style={{
                    background: "linear-gradient(135deg, #2C73FF, #1a55d4)",
                    borderRadius: 8,
                    width: 32, height: 32,
                    display: "flex", alignItems: "center", justifyContent: "center",
                  }}>
                    <TrendingUp size={16} color="white" />
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 16, color: "#111827" }}>Razorpay Recommendations</div>
                    <div style={{ fontSize: 12, color: "#9CA3AF" }}>Products that can boost your revenue</div>
                  </div>
                </div>
                <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  {result.razorpay_recommendations.map((rec, i) => (
                    <RecommendationCard key={i} rec={rec} isRazorpay={true} />
                  ))}
                </div>
              </div>
            )}

            {/* General Recommendations */}
            {result.general_recommendations?.length > 0 && (
              <div>
                <div style={{
                  display: "flex", alignItems: "center", gap: 10, marginBottom: 16,
                }}>
                  <div style={{
                    background: "linear-gradient(135deg, #374151, #1F2937)",
                    borderRadius: 8,
                    width: 32, height: 32,
                    display: "flex", alignItems: "center", justifyContent: "center",
                  }}>
                    <Search size={16} color="white" />
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 16, color: "#111827" }}>Website Improvements</div>
                    <div style={{ fontSize: 12, color: "#9CA3AF" }}>Optimise your site for more conversions</div>
                  </div>
                </div>
                <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  {result.general_recommendations.map((rec, i) => (
                    <RecommendationCard key={i} rec={rec} isRazorpay={false} />
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Footer */}
          <div style={{
            marginTop: 60,
            textAlign: "center",
            paddingTop: 24,
            borderTop: "1px solid #E5E7EB",
          }}>
            <div style={{ fontSize: 13, color: "#9CA3AF" }}>
              Scores are computed using SEO heuristics, Google PageSpeed Insights, and AI content analysis.{" "}
              <a href="https://razorpay.com" target="_blank" rel="noopener noreferrer"
                style={{ color: "#2C73FF", fontWeight: 500 }}>
                Powered by Razorpay ↗
              </a>
            </div>
          </div>
        </div>
      )}

      {/* Empty state */}
      {!loading && !result && !error && (
        <div style={{ maxWidth: 800, margin: "60px auto", padding: "0 24px", textAlign: "center" }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 20 }}>
            {[
              { icon: "🔍", title: "SEO Analysis", desc: "Title, meta, schema, H-tags, image alt scores" },
              { icon: "⚡", title: "Performance", desc: "LCP, CLS, TTI via Google PageSpeed Insights" },
              { icon: "💳", title: "Payment Detection", desc: "Identify gateways, UPI support, checkout flow" },
              { icon: "✍️", title: "AI Content Score", desc: "Claude analyzes readability & product descriptions" },
              { icon: "🛡️", title: "Trust Signals", desc: "Policies, contact info, reviews, social proof" },
              { icon: "📈", title: "Razorpay Fit", desc: "Tailored product recommendations by gap" },
            ].map((f, i) => (
              <div key={i} style={{
                background: "white",
                borderRadius: 12,
                padding: "24px 20px",
                border: "1px solid #E5E7EB",
                textAlign: "center",
              }}>
                <div style={{ fontSize: 32, marginBottom: 12 }}>{f.icon}</div>
                <div style={{ fontWeight: 600, fontSize: 14, color: "#111827", marginBottom: 6 }}>{f.title}</div>
                <div style={{ fontSize: 12, color: "#9CA3AF", lineHeight: 1.6 }}>{f.desc}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function LoadingSpinner({ size = 20, color = "white" }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke={color}
      strokeWidth="2.5"
      strokeLinecap="round"
      style={{
        animation: "spin 0.8s linear infinite",
      }}
    >
      <style>{`@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }`}</style>
      <path d="M21 12a9 9 0 11-6.219-8.56" />
    </svg>
  );
}
