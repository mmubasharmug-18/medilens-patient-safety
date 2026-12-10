import { motion } from "framer-motion";
import { useEffect, useState } from "react";
import { BODY_PHOTO } from "../lib/bodyPhoto.js";
import AnatomyFigure, { AnatomyDefs, ORGAN_SHAPES } from "./AnatomyFigure.jsx";

const TONES = { low: "ok", moderate: "warn", high: "danger" };

const SHIFT = 290;

function useWide() {
  const query = "(min-width: 1024px)";
  const [wide, setWide] = useState(() => (typeof window !== "undefined" && window.matchMedia ? window.matchMedia(query).matches : true));
  useEffect(() => {
    if (!window.matchMedia) return undefined;
    const media = window.matchMedia(query);
    const listener = (event) => setWide(event.matches);
    media.addEventListener("change", listener);
    return () => media.removeEventListener("change", listener);
  }, []);
  return wide;
}

function usePhoto() {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const image = new Image();
    image.onload = () => setReady(true);
    image.onerror = () => setReady(false);
    image.src = BODY_PHOTO.src;
  }, []);
  return ready;
}

function showGrid() {
  return typeof window !== "undefined" && window.location.search.includes("grid");
}

function Overlay({ organ, photo }) {
  if (photo) {
    const spot = BODY_PHOTO.spots[organ.key];
    return <circle cx={spot.x} cy={spot.y} r={spot.r} />;
  }
  const shape = ORGAN_SHAPES[organ.key];
  if (shape.parts) {
    return shape.parts.map((part, index) => (
      <ellipse key={index} cx={part.cx} cy={part.cy} rx={part.rx} ry={part.ry} transform={`rotate(${part.rotate} ${part.cx} ${part.cy})`} />
    ));
  }
  return <path d={shape.d} />;
}

export default function BodyMap({ organs, selected, onSelect, card }) {
  const wide = useWide();
  const photo = usePhoto();
  const spotOf = (key) => (photo ? [BODY_PHOTO.spots[key].x, BODY_PHOTO.spots[key].y] : ORGAN_SHAPES[key].spot);
  const active = organs.find((organ) => organ.key === selected) || organs[0];
  const [hx, hy] = spotOf(active.key);
  const target = [hx + SHIFT, hy];

  return (
    <div className="relative overflow-hidden rounded-2xl" style={{ background: "radial-gradient(60% 55% at 62% 45%, var(--card-bg) 0%, var(--well-bg) 100%)" }}>
      <svg
        viewBox={wide ? "0 0 780 800" : `${SHIFT} 0 400 800`}
        className="mx-auto block w-full max-w-[34rem] lg:max-w-none"
        role="group"
        aria-label="Body map with kidney, liver and stomach load"
      >
        <AnatomyDefs />
        <defs>
          <filter id="organ-glow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="6" />
          </filter>
        </defs>

        <g transform={`translate(${SHIFT} 0)`}>
          {photo ? (
            <image href={BODY_PHOTO.src} x="0" y="0" width="400" height="800" preserveAspectRatio="xMidYMid meet" />
          ) : (
            <AnatomyFigure />
          )}
          {showGrid() &&
            Array.from({ length: 17 }, (_, index) => index * 50).map((line) => (
              <g key={line} stroke="#2563eb" strokeOpacity="0.35" strokeWidth="0.6" fontSize="9" fill="#2563eb">
                <line x1="0" y1={line} x2="400" y2={line} />
                <line x1={line} y1="0" x2={line} y2="800" />
                <text x="2" y={line - 2} stroke="none">{line}</text>
                <text x={line + 2} y="10" stroke="none">{line}</text>
              </g>
            ))}

          {organs.map((organ) => {
            const tone = TONES[organ.level];
            const isActive = organ.key === active.key;
            return (
              <g key={organ.key} className={`tone-${tone}`} pointerEvents="none">
                <g fill="var(--tone)" opacity={isActive ? 0.85 : 0.5} filter="url(#organ-glow)">
                  <Overlay organ={organ} photo={photo} />
                </g>
                <g fill="var(--tone)" fillOpacity={isActive ? 0.28 : 0.16} stroke="var(--tone)" strokeWidth={isActive ? 3 : 2} strokeLinejoin="round">
                  <Overlay organ={organ} photo={photo} />
                </g>
              </g>
            );
          })}

          {organs.map((organ) => {
            const [x, y] = spotOf(organ.key);
            const tone = TONES[organ.level];
            const isActive = organ.key === active.key;
            return (
              <g
                key={organ.key}
                className={`tone-${tone}`}
                role="button"
                tabIndex={0}
                aria-pressed={isActive}
                aria-label={`${organ.label}, ${organ.percent} percent load, ${organ.level}`}
                onClick={() => onSelect(organ.key)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    onSelect(organ.key);
                  }
                }}
                style={{ cursor: "pointer", outline: "none" }}
              >
                <motion.circle
                  cx={x}
                  cy={y}
                  r={18}
                  fill="none"
                  stroke="var(--tone)"
                  strokeWidth="2"
                  initial={{ opacity: 0.8, r: 18 }}
                  animate={{ opacity: [0.8, 0, 0.8], r: [18, 34, 18] }}
                  transition={{ duration: 2.4, repeat: Infinity, ease: "easeOut" }}
                />
                <circle cx={x} cy={y} r={20} fill="transparent" />
                <circle cx={x} cy={y} r={isActive ? 15 : 12} fill="var(--tone)" stroke="#ffffff" strokeWidth="3.5" />
                <text x={x} y={y + 4} textAnchor="middle" fontSize="13" fontWeight="800" fill="#ffffff" style={{ pointerEvents: "none" }}>
                  {organ.contributors.length}
                </text>
              </g>
            );
          })}
        </g>

        {wide && (
          <g className={`tone-${TONES[active.level]}`} pointerEvents="none">
            <motion.path
              key={active.key}
              d={`M314 84 C380 84 ${target[0] - 90} ${target[1]} ${target[0] - 14} ${target[1]}`}
              fill="none"
              stroke="var(--tone)"
              strokeWidth="2"
              initial={{ pathLength: 0, opacity: 0 }}
              animate={{ pathLength: 1, opacity: 0.9 }}
              transition={{ duration: 0.6, ease: "easeOut" }}
            />
            <circle cx="314" cy="84" r="5" fill="var(--tone)" />
          </g>
        )}
      </svg>

      <div className="mt-4 lg:absolute lg:left-[2%] lg:top-[3%] lg:mt-0 lg:w-[38%]">{card}</div>
    </div>
  );
}
