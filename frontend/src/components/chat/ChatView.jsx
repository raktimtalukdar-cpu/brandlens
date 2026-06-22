import { useState, useRef, useEffect } from "react";
import axios from "axios";
import {
  ArrowLeft, Send, ExternalLink, Zap, ChevronDown,
  RefreshCw, Copy, Check,
} from "lucide-react";

const EXPERT_META = {
  gtm: {
    avatar: "🚀", name: "GTM Expert", tagline: "Go-to-Market & Growth",
    color: "#2C73FF", bg: "rgba(44,115,255,0.1)", border: "rgba(44,115,255,0.25)",
    suggestions: [
      "What's my biggest growth opportunity?",
      "Which channels should I double down on?",
      "How do I reduce my CAC?",
      "Write me a 90-day GTM plan",
    ],
  },
  brand: {
    avatar: "✨", name: "Brand Expert", tagline: "Brand Strategy & Identity",
    color: "#7C3AED", bg: "rgba(124,58,237,0.1)", border: "rgba(124,58,237,0.25)",
    suggestions: [
      "How strong is my brand identity?",
      "What's my positioning vs competitors?",
      "How do I improve my social presence?",
      "Write a brand voice guide",
    ],
  },
  performance: {
    avatar: "📈", name: "Performance Expert", tagline: "Performance Marketing & CRO",
    color: "#059669", bg: "rgba(5,150,105,0.1)", border: "rgba(5,150,105,0.25)",
    suggestions: [
      "Where am I losing conversions?",
      "How do I improve checkout CVR?",
      "What's my paid ads strategy?",
      "Top 3 A/B tests to run now",
    ],
  },
};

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

export default function ChatView({ sessionData, expert, onBack, onSwitchExpert }) {
  const meta = EXPERT_META[expert];
  const { analysis, brand, social_profiles, session_id, competitor_insights } = sessionData;

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [welcomeSent, setWelcomeSent] = useState(false);
  const [copiedIdx, setCopiedIdx] = useState(null);

  const chatEndRef = useRef(null);
  const inputRef = useRef(null);
  const readerRef = useRef(null);

  // On mount or expert change, add welcome message
  useEffect(() => {
    const welcomeText = meta
      ? `Hi! I'm your ${meta.name}. I've already analysed **${brand}**'s website and have full context on your scores, payment setup, and social presence. What do you want to work on?`
      : "";
    setMessages([{ role: "assistant", content: welcomeText, ts: Date.now() }]);
    setWelcomeSent(true);
    inputRef.current?.focus();
  }, [expert]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streaming]);

  const sendMessage = async (text) => {
    const userText = (text || input).trim();
    if (!userText || streaming) return;
    setInput("");

    const newHistory = [...messages, { role: "user", content: userText, ts: Date.now() }];
    setMessages(newHistory);
    setStreaming(true);

    // Add empty assistant message that we'll fill in
    const assistantIdx = newHistory.length;
    setMessages(prev => [...prev, { role: "assistant", content: "", ts: Date.now() }]);

    try {
      const response = await fetch("/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id,
          expert,
          message: userText,
          history: messages
            .filter(m => m.role !== "system")
            .map(m => ({ role: m.role, content: m.content })),
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      readerRef.current = reader;
      const decoder = new TextDecoder();
      let accumulated = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split("\n");

        for (const line of lines) {
          if (!line.startsWith("data:")) continue;
          const raw = line.slice(5).trim();
          if (raw === "[DONE]") break;
          try {
            const evt = JSON.parse(raw);
            if (evt.text) {
              accumulated += evt.text;
              setMessages(prev => {
                const updated = [...prev];
                updated[assistantIdx] = { ...updated[assistantIdx], content: accumulated };
                return updated;
              });
            }
            if (evt.error) {
              accumulated += `\n\n⚠️ ${evt.error}`;
              setMessages(prev => {
                const updated = [...prev];
                updated[assistantIdx] = { ...updated[assistantIdx], content: accumulated };
                return updated;
              });
            }
          } catch (e) {
            // skip malformed
          }
        }
      }
    } catch (err) {
      setMessages(prev => {
        const updated = [...prev];
        updated[assistantIdx] = {
          ...updated[assistantIdx],
          content: `Sorry, I ran into an error: ${err.message}. Please try again.`,
        };
        return updated;
      });
    } finally {
      setStreaming(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleCopy = (content, idx) => {
    navigator.clipboard.writeText(content);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 2000);
  };

  return (
    <div style={{
      height: "100vh",
      background: "#0a0a14",
      display: "grid",
      gridTemplateColumns: "280px 1fr",
    }}>
      {/* ── Left Sidebar ── */}
      <div style={{
        borderRight: "1px solid rgba(255,255,255,0.06)",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
      }}>
        {/* Logo */}
        <div style={{
          padding: "16px 18px",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
          display: "flex", alignItems: "center", gap: 8,
        }}>
          <div style={{
            width: 26, height: 26, borderRadius: 7,
            background: "linear-gradient(135deg, #2C73FF, #7C3AED)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <Zap size={12} color="white" fill="white" />
          </div>
          <span style={{ fontSize: 13, fontWeight: 700, color: "white" }}>BrandLens</span>
        </div>

        {/* Brand info */}
        <div style={{
          padding: "14px 16px",
          borderBottom: "1px solid rgba(255,255,255,0.05)",
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
            <img
              src={`https://www.google.com/s2/favicons?domain=${new URL(analysis.url).hostname}&sz=32`}
              alt="" style={{ width: 20, height: 20, borderRadius: 4 }}
              onError={e => { e.target.style.display = "none"; }}
            />
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: "white", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {brand}
              </div>
              <div style={{ fontSize: 10, color: "#374151" }}>
                Score: {analysis.overall_score}/{analysis.max_score} · {analysis.grade}
              </div>
            </div>
          </div>

          {/* Category bars */}
          <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
            {Object.entries(analysis.categories || {}).map(([key, cat]) => {
              const m = CATEGORY_LABELS[key] || { label: key, icon: "📊" };
              const pct = (cat.score / cat.max) * 100;
              return (
                <div key={key} style={{ display: "flex", alignItems: "center", gap: 7 }}>
                  <span style={{ fontSize: 9, width: 12 }}>{m.icon}</span>
                  <div style={{ flex: 1, height: 3, background: "rgba(255,255,255,0.06)", borderRadius: 99, overflow: "hidden" }}>
                    <div style={{
                      height: "100%", width: `${pct}%`,
                      background: GRADE_COLORS[cat.grade] || "#374151",
                      borderRadius: 99,
                    }} />
                  </div>
                  <span style={{ fontSize: 9, color: GRADE_COLORS[cat.grade], minWidth: 20, textAlign: "right" }}>
                    {cat.grade}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Expert switcher */}
        <div style={{
          padding: "12px 16px",
          borderBottom: "1px solid rgba(255,255,255,0.05)",
        }}>
          <div style={{ fontSize: 10, color: "#374151", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 8 }}>
            Active Expert
          </div>
          <div style={{
            background: meta.bg,
            border: `1px solid ${meta.border}`,
            borderRadius: 10,
            padding: "10px 12px",
            display: "flex", alignItems: "center", gap: 10,
          }}>
            <span style={{ fontSize: 20 }}>{meta.avatar}</span>
            <div>
              <div style={{ fontSize: 12, fontWeight: 700, color: "white" }}>{meta.name}</div>
              <div style={{ fontSize: 10, color: meta.color }}>{meta.tagline}</div>
            </div>
          </div>

          {/* Switch expert buttons */}
          <div style={{ marginTop: 8, display: "flex", flexDirection: "column", gap: 4 }}>
            {Object.entries(EXPERT_META).filter(([id]) => id !== expert).map(([id, em]) => (
              <button
                key={id}
                onClick={() => onSwitchExpert(id)}
                style={{
                  display: "flex", alignItems: "center", gap: 8,
                  background: "none", border: "1px solid rgba(255,255,255,0.06)",
                  borderRadius: 8, padding: "7px 10px",
                  color: "#4B5563", fontSize: 11, cursor: "pointer",
                  textAlign: "left", transition: "all 0.15s",
                }}
                onMouseEnter={e => { e.currentTarget.style.background = "rgba(255,255,255,0.04)"; e.currentTarget.style.color = "#9CA3AF"; }}
                onMouseLeave={e => { e.currentTarget.style.background = "none"; e.currentTarget.style.color = "#4B5563"; }}
              >
                <span style={{ fontSize: 14 }}>{em.avatar}</span>
                <span>Switch to {em.name}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Quick stats */}
        <div style={{ padding: "12px 16px", flex: 1, overflowY: "auto" }}>
          <div style={{ fontSize: 10, color: "#374151", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 10 }}>
            Key Signals
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
            {analysis.payment_gateways?.slice(0, 2).map(gw => (
              <div key={gw} style={{ fontSize: 11, color: "#6B7280" }}>
                <span style={{ color: "#10B981" }}>✓ </span>{gw}
              </div>
            ))}
            {analysis.competitors?.slice(0, 2).map(c => (
              <div key={c.id} style={{ fontSize: 11, color: "#6B7280" }}>
                <span style={{ color: "#F59E0B" }}>⚠ </span>{c.display}
              </div>
            ))}
            {analysis.aov_estimate && (
              <div style={{ fontSize: 11, color: "#6B7280" }}>
                AOV: ₹{analysis.aov_estimate.toLocaleString("en-IN")}
              </div>
            )}
            {Object.entries(social_profiles || {}).filter(([, v]) => v && !v.error).map(([platform, data]) => (
              <div key={platform} style={{ fontSize: 11, color: "#6B7280" }}>
                {platform === "instagram" ? "📸" : "▶"} {data.followers || data.subscribers || "—"}{" "}
                {platform === "instagram" ? "followers" : "subs"}
              </div>
            ))}
          </div>
        </div>

        {/* Competitors mini-list */}
        {competitor_insights?.competitors?.length > 0 && (
          <div style={{
            padding: "12px 16px",
            borderTop: "1px solid rgba(255,255,255,0.05)",
          }}>
            <div style={{ fontSize: 10, color: "#374151", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 8 }}>
              🔭 Top Rivals
            </div>
            {competitor_insights.competitors.slice(0, 3).map((c, i) => (
              <div key={i} style={{ fontSize: 11, color: "#4B5563", marginBottom: 3 }}>
                <span style={{ color: "#EF4444" }}>· </span>{c.name}
              </div>
            ))}
          </div>
        )}

        {/* Back button */}
        <div style={{
          padding: "12px 16px",
          borderTop: "1px solid rgba(255,255,255,0.05)",
        }}>
          <button
            onClick={onBack}
            style={{
              display: "flex", alignItems: "center", gap: 6,
              background: "none", border: "none",
              color: "#374151", fontSize: 12, cursor: "pointer",
              padding: 0,
            }}
            onMouseEnter={e => e.currentTarget.style.color = "#6B7280"}
            onMouseLeave={e => e.currentTarget.style.color = "#374151"}
          >
            <ArrowLeft size={12} /> Back to experts
          </button>
        </div>
      </div>

      {/* ── Main Chat Area ── */}
      <div style={{
        display: "flex",
        flexDirection: "column",
        height: "100vh",
        overflow: "hidden",
      }}>
        {/* Chat header */}
        <div style={{
          padding: "14px 24px",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
          display: "flex", alignItems: "center", gap: 12,
          background: "rgba(0,0,0,0.2)",
        }}>
          <div style={{
            width: 36, height: 36, borderRadius: 10,
            background: meta.bg, border: `1px solid ${meta.border}`,
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: 18,
          }}>
            {meta.avatar}
          </div>
          <div>
            <div style={{ fontSize: 14, fontWeight: 700, color: "white" }}>{meta.name}</div>
            <div style={{ fontSize: 11, color: meta.color }}>{meta.tagline} · {brand}</div>
          </div>
        </div>

        {/* Messages */}
        <div style={{
          flex: 1,
          overflowY: "auto",
          padding: "24px",
          display: "flex",
          flexDirection: "column",
          gap: 20,
        }}>
          {messages.map((msg, i) => (
            <MessageBubble
              key={i}
              msg={msg}
              expertMeta={meta}
              onCopy={(c) => handleCopy(c, i)}
              copied={copiedIdx === i}
              isStreaming={streaming && i === messages.length - 1 && msg.role === "assistant"}
            />
          ))}

          {/* Suggestions (only when not streaming + last message is assistant) */}
          {!streaming && messages.length <= 2 && (
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8, paddingLeft: 48 }}>
              {meta.suggestions.map((s, i) => (
                <button
                  key={i}
                  onClick={() => sendMessage(s)}
                  style={{
                    background: "rgba(255,255,255,0.04)",
                    border: "1px solid rgba(255,255,255,0.1)",
                    borderRadius: 99,
                    padding: "7px 14px",
                    fontSize: 12,
                    color: "#9CA3AF",
                    cursor: "pointer",
                    transition: "all 0.15s",
                    textAlign: "left",
                  }}
                  onMouseEnter={e => { e.currentTarget.style.background = meta.bg; e.currentTarget.style.color = "white"; e.currentTarget.style.borderColor = meta.border; }}
                  onMouseLeave={e => { e.currentTarget.style.background = "rgba(255,255,255,0.04)"; e.currentTarget.style.color = "#9CA3AF"; e.currentTarget.style.borderColor = "rgba(255,255,255,0.1)"; }}
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          <div ref={chatEndRef} />
        </div>

        {/* Input area */}
        <div style={{
          padding: "16px 24px 20px",
          borderTop: "1px solid rgba(255,255,255,0.06)",
          background: "rgba(0,0,0,0.2)",
        }}>
          <div style={{
            display: "flex",
            gap: 10,
            background: "rgba(255,255,255,0.04)",
            border: `1px solid ${streaming ? meta.border : "rgba(255,255,255,0.1)"}`,
            borderRadius: 14,
            padding: "4px 4px 4px 16px",
            transition: "border-color 0.2s",
          }}>
            <textarea
              ref={inputRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={`Ask ${meta.name} anything about ${brand}…`}
              rows={1}
              style={{
                flex: 1,
                background: "transparent",
                border: "none",
                outline: "none",
                resize: "none",
                fontSize: 14,
                color: "white",
                fontFamily: "inherit",
                lineHeight: 1.6,
                padding: "10px 0",
                maxHeight: 120,
                overflowY: "auto",
              }}
              onInput={e => {
                e.target.style.height = "auto";
                e.target.style.height = Math.min(e.target.scrollHeight, 120) + "px";
              }}
              disabled={streaming}
            />
            <button
              onClick={() => sendMessage()}
              disabled={!input.trim() || streaming}
              style={{
                width: 40, height: 40,
                borderRadius: 10,
                background: input.trim() && !streaming
                  ? `linear-gradient(135deg, ${meta.color}, ${meta.color}cc)`
                  : "rgba(255,255,255,0.06)",
                border: "none",
                cursor: input.trim() && !streaming ? "pointer" : "not-allowed",
                display: "flex", alignItems: "center", justifyContent: "center",
                flexShrink: 0,
                alignSelf: "flex-end",
                marginBottom: 2,
                transition: "background 0.2s",
              }}
            >
              {streaming
                ? <StreamingDots />
                : <Send size={16} color={input.trim() ? "white" : "#374151"} />
              }
            </button>
          </div>
          <div style={{ marginTop: 8, fontSize: 11, color: "#1F2937", textAlign: "center" }}>
            Press Enter to send · Shift+Enter for new line
          </div>
        </div>
      </div>
    </div>
  );
}


function MessageBubble({ msg, expertMeta, onCopy, copied, isStreaming }) {
  const isUser = msg.role === "user";
  const content = msg.content;

  // Simple markdown → JSX (bold, bullet lists)
  const renderContent = (text) => {
    if (!text) return isStreaming ? <StreamingCursor /> : null;

    const parts = [];
    const lines = text.split("\n");

    lines.forEach((line, li) => {
      // Bold: **text**
      const boldParts = line.split(/\*\*(.*?)\*\*/g);
      const rendered = boldParts.map((p, i) =>
        i % 2 === 1 ? <strong key={i} style={{ color: "white" }}>{p}</strong> : p
      );

      if (line.startsWith("- ") || line.startsWith("• ")) {
        parts.push(
          <div key={li} style={{ display: "flex", gap: 8, marginBottom: 4 }}>
            <span style={{ color: expertMeta.color, flexShrink: 0 }}>·</span>
            <span>{rendered.slice(1)}</span>
          </div>
        );
      } else if (/^\d+\.\s/.test(line)) {
        const numMatch = line.match(/^(\d+)\.\s(.*)/);
        if (numMatch) {
          parts.push(
            <div key={li} style={{ display: "flex", gap: 8, marginBottom: 4 }}>
              <span style={{ color: expertMeta.color, flexShrink: 0, minWidth: 16 }}>{numMatch[1]}.</span>
              <span>{numMatch[2]}</span>
            </div>
          );
        }
      } else if (line === "") {
        parts.push(<div key={li} style={{ height: 8 }} />);
      } else {
        parts.push(<div key={li}>{rendered}</div>);
      }
    });

    return (
      <>
        {parts}
        {isStreaming && <StreamingCursor />}
      </>
    );
  };

  if (isUser) {
    return (
      <div style={{ display: "flex", justifyContent: "flex-end" }}>
        <div style={{
          maxWidth: "70%",
          background: "rgba(255,255,255,0.07)",
          border: "1px solid rgba(255,255,255,0.1)",
          borderRadius: "16px 16px 4px 16px",
          padding: "12px 16px",
          fontSize: 14,
          color: "#E5E7EB",
          lineHeight: 1.6,
        }}>
          {content}
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
      <div style={{
        width: 32, height: 32, borderRadius: 8, flexShrink: 0,
        background: expertMeta.bg,
        border: `1px solid ${expertMeta.border}`,
        display: "flex", alignItems: "center", justifyContent: "center",
        fontSize: 16,
      }}>
        {expertMeta.avatar}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{
          background: "rgba(255,255,255,0.03)",
          border: "1px solid rgba(255,255,255,0.06)",
          borderRadius: "4px 16px 16px 16px",
          padding: "14px 16px",
          fontSize: 14,
          color: "#D1D5DB",
          lineHeight: 1.7,
        }}>
          {renderContent(content)}
        </div>
        {content && !isStreaming && (
          <button
            onClick={() => onCopy(content)}
            style={{
              display: "flex", alignItems: "center", gap: 4,
              marginTop: 6,
              background: "none", border: "none",
              color: copied ? "#10B981" : "#374151",
              fontSize: 11, cursor: "pointer", padding: 0,
              transition: "color 0.2s",
            }}
          >
            {copied ? <Check size={11} /> : <Copy size={11} />}
            {copied ? "Copied" : "Copy"}
          </button>
        )}
      </div>
    </div>
  );
}


function StreamingCursor() {
  return (
    <span style={{
      display: "inline-block",
      width: 2, height: "1em",
      background: "#9CA3AF",
      marginLeft: 2,
      animation: "blink 1s step-end infinite",
      verticalAlign: "text-bottom",
    }}>
      <style>{`@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }`}</style>
    </span>
  );
}

function StreamingDots() {
  return (
    <div style={{ display: "flex", gap: 3, alignItems: "center" }}>
      {[0, 1, 2].map(i => (
        <div key={i} style={{
          width: 4, height: 4, borderRadius: "50%",
          background: "#9CA3AF",
          animation: `bounce 1.2s ${i * 0.2}s ease-in-out infinite`,
        }} />
      ))}
      <style>{`@keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4px)} }`}</style>
    </div>
  );
}
