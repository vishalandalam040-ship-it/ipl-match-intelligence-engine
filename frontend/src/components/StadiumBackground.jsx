import React, { useEffect, useRef } from "react";

export default function StadiumBackground({ filterMode = "clean" }) {
  const spotRef = useRef(null);

  useEffect(() => {
    let targetX = window.innerWidth * 0.5;
    let targetY = window.innerHeight * 0.3;
    let currentX = targetX;
    let currentY = targetY;
    let rafId;

    const onMove = (e) => {
      targetX = e.clientX;
      targetY = e.clientY;
    };

    const tick = () => {
      currentX += (targetX - currentX) * 0.08;
      currentY += (targetY - currentY) * 0.08;
      if (spotRef.current) {
        spotRef.current.style.background = `radial-gradient(640px circle at ${currentX}px ${currentY}px, var(--spotlight-color), transparent 70%)`;
      }
      rafId = requestAnimationFrame(tick);
    };

    window.addEventListener("pointermove", onMove, { passive: true });
    rafId = requestAnimationFrame(tick);
    return () => {
      window.removeEventListener("pointermove", onMove);
      cancelAnimationFrame(rafId);
    };
  }, []);

  return (
    <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
      {/* Layer 1: Perspective Cricket Field Geometry SVG */}
      <svg
        className="absolute inset-0 w-full h-full opacity-[0.06]"
        viewBox="0 0 1440 900"
        preserveAspectRatio="xMidYMid slice"
        fill="none"
      >
        <ellipse cx="720" cy="480" rx="620" ry="360" stroke="currentColor" strokeWidth="1.5" strokeDasharray="6 6" />
        <ellipse cx="720" cy="480" rx="360" ry="210" stroke="currentColor" strokeWidth="1.2" />
        <rect x="692" y="340" width="56" height="280" rx="4" stroke="currentColor" strokeWidth="1.2" />
        <line x1="660" y1="380" x2="780" y2="380" stroke="currentColor" strokeWidth="1.2" />
        <line x1="660" y1="580" x2="780" y2="580" stroke="currentColor" strokeWidth="1.2" />
        <line x1="720" y1="60" x2="720" y2="860" stroke="currentColor" strokeWidth="0.7" strokeDasharray="3 8" />
        <line x1="60" y1="480" x2="1380" y2="480" stroke="currentColor" strokeWidth="0.7" strokeDasharray="3 8" />
      </svg>

      {/* Layer 2: Interactive Cursor Spotlight */}
      <div ref={spotRef} className="absolute inset-0 transition-opacity duration-300" />

      {/* Layer 3: Broadcast Filter Mode */}
      {filterMode === "grid" && (
        <div
          className="absolute inset-0"
          style={{
            backgroundImage:
              "linear-gradient(to right, var(--grid-color) 1px, transparent 1px), linear-gradient(to bottom, var(--grid-color) 1px, transparent 1px)",
            backgroundSize: "36px 36px",
          }}
        />
      )}
      {filterMode === "bloom" && (
        <div
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(ellipse 80% 45% at 50% 0%, var(--spotlight-color), transparent 70%)",
          }}
        />
      )}
    </div>
  );
}
