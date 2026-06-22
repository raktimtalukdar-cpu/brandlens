import { useState, useRef, useEffect, useCallback } from "react";
import axios from "axios";
import AnalysisPage from "./components/chat/AnalysisPage";
import ExpertSelect from "./components/chat/ExpertSelect";
import ChatView from "./components/chat/ChatView";

// ── App stages ────────────────────────────────────────────────────────────────
// "input"    → URL + social handle form
// "loading"  → full-screen analysis progress
// "experts"  → choose which expert to chat with
// "chat"     → chat interface with selected expert

export default function App() {
  const [stage, setStage] = useState("input");
  const [sessionData, setSessionData] = useState(null);  // {session_id, analysis, social_profiles, brand}
  const [expert, setExpert] = useState(null);             // "gtm" | "brand" | "performance"
  const [loadingStep, setLoadingStep] = useState(0);
  const [error, setError] = useState("");

  const LOADING_STEPS = [
    "Fetching website content…",
    "Analysing SEO signals…",
    "Checking performance metrics…",
    "Detecting payment gateways…",
    "Scoring content with AI…",
    "Scraping social profiles…",
    "Building your expert brief…",
  ];

  const handleAnalyze = async ({ url, instagram, youtube }) => {
    setStage("loading");
    setLoadingStep(0);
    setError("");

    // Animate steps
    let step = 0;
    const stepTimer = setInterval(() => {
      step = Math.min(step + 1, LOADING_STEPS.length - 1);
      setLoadingStep(step);
    }, 1800);

    try {
      const { data } = await axios.post("/api/session/start", {
        url,
        instagram: instagram || undefined,
        youtube: youtube || undefined,
      });
      clearInterval(stepTimer);
      setSessionData(data);
      setStage("experts");
    } catch (err) {
      clearInterval(stepTimer);
      const msg = err.response?.data?.detail || err.message || "Analysis failed";
      setError(msg);
      setStage("input");
    }
  };

  const handleSelectExpert = (expertId) => {
    setExpert(expertId);
    setStage("chat");
  };

  const handleBack = () => {
    if (stage === "chat") {
      setExpert(null);
      setStage("experts");
    } else if (stage === "experts") {
      setStage("input");
      setSessionData(null);
    }
  };

  const handleRestart = () => {
    setStage("input");
    setSessionData(null);
    setExpert(null);
    setError("");
  };

  if (stage === "loading") {
    return <LoadingScreen steps={LOADING_STEPS} currentStep={loadingStep} />;
  }

  if (stage === "experts" && sessionData) {
    return (
      <ExpertSelect
        sessionData={sessionData}
        onSelect={handleSelectExpert}
        onBack={handleRestart}
      />
    );
  }

  if (stage === "chat" && sessionData && expert) {
    return (
      <ChatView
        sessionData={sessionData}
        expert={expert}
        onBack={handleBack}
        onSwitchExpert={(e) => setExpert(e)}
      />
    );
  }

  // Default: input
  return <AnalysisPage onAnalyze={handleAnalyze} error={error} />;
}


function LoadingScreen({ steps, currentStep }) {
  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #0d0d1a 100%)",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      padding: 24,
    }}>
      {/* Animated ring */}
      <div style={{ position: "relative", marginBottom: 48 }}>
        <svg width={100} height={100} viewBox="0 0 100 100" style={{ transform: "rotate(-90deg)" }}>
          <circle cx={50} cy={50} r={44} fill="none" stroke="rgba(44,115,255,0.15)" strokeWidth={6} />
          <circle
            cx={50} cy={50} r={44}
            fill="none"
            stroke="#2C73FF"
            strokeWidth={6}
            strokeLinecap="round"
            strokeDasharray={`${2 * Math.PI * 44}`}
            strokeDashoffset={`${2 * Math.PI * 44 * (1 - (currentStep + 1) / steps.length)}`}
            style={{ transition: "stroke-dashoffset 1.5s ease" }}
          />
        </svg>
        <div style={{
          position: "absolute", inset: 0,
          display: "flex", alignItems: "center", justifyContent: "center",
          fontSize: 22, fontWeight: 700, color: "white",
        }}>
          {Math.round(((currentStep + 1) / steps.length) * 100)}%
        </div>
      </div>

      <div style={{ textAlign: "center", maxWidth: 400 }}>
        <div style={{ fontSize: 20, fontWeight: 700, color: "white", marginBottom: 8 }}>
          Analysing your website
        </div>
        <div style={{
          fontSize: 14, color: "#60A5FA", marginBottom: 40,
          minHeight: 22,
          transition: "opacity 0.3s",
        }}>
          {steps[currentStep]}
        </div>

        {/* Step list */}
        <div style={{ display: "flex", flexDirection: "column", gap: 10, textAlign: "left" }}>
          {steps.map((step, i) => (
            <div key={i} style={{
              display: "flex", alignItems: "center", gap: 12,
              opacity: i > currentStep ? 0.3 : 1,
              transition: "opacity 0.4s",
            }}>
              <div style={{
                width: 20, height: 20, borderRadius: "50%", flexShrink: 0,
                background: i < currentStep ? "#10B981" : i === currentStep ? "#2C73FF" : "rgba(255,255,255,0.1)",
                display: "flex", alignItems: "center", justifyContent: "center",
                fontSize: 11, color: "white", fontWeight: 700,
                transition: "background 0.4s",
              }}>
                {i < currentStep ? "✓" : i + 1}
              </div>
              <span style={{ fontSize: 13, color: i === currentStep ? "white" : "#9CA3AF" }}>
                {step}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
