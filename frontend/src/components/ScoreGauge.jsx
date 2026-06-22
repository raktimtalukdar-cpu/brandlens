import { useEffect, useRef, useState } from "react";

const GRADE_COLORS = {
  A: "#10B981",
  B: "#3B82F6",
  C: "#F59E0B",
  D: "#F97316",
  F: "#EF4444",
};

export default function ScoreGauge({ score, max = 100, grade, size = 180, strokeWidth = 12 }) {
  const [animated, setAnimated] = useState(0);
  const animRef = useRef(null);

  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const pct = animated / max;
  const dashOffset = circumference * (1 - pct);
  const color = GRADE_COLORS[grade] || "#9CA3AF";

  useEffect(() => {
    let start = null;
    const duration = 1000;
    const from = 0;
    const to = score;

    function step(ts) {
      if (!start) start = ts;
      const progress = Math.min((ts - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setAnimated(Math.round(from + (to - from) * eased));
      if (progress < 1) animRef.current = requestAnimationFrame(step);
    }

    animRef.current = requestAnimationFrame(step);
    return () => cancelAnimationFrame(animRef.current);
  }, [score]);

  return (
    <div style={{ position: "relative", width: size, height: size }}>
      <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
        {/* Background track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#E5E7EB"
          strokeWidth={strokeWidth}
        />
        {/* Score arc */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={dashOffset}
          style={{ transition: "stroke-dashoffset 0.1s linear" }}
        />
      </svg>
      {/* Center label */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 2,
        }}
      >
        <span style={{ fontSize: size > 120 ? 40 : 24, fontWeight: 800, color, lineHeight: 1 }}>
          {animated}
        </span>
        <span style={{ fontSize: 12, color: "#6B7280", fontWeight: 500 }}>/ {max}</span>
        {grade && (
          <span
            style={{
              fontSize: 14,
              fontWeight: 700,
              color: "white",
              background: color,
              borderRadius: 6,
              padding: "1px 8px",
              marginTop: 4,
            }}
          >
            {grade}
          </span>
        )}
      </div>
    </div>
  );
}
