export const ORGAN_SHAPES = {
  liver: {
    d: "M138 272 C146 252 178 248 208 260 C218 272 210 292 190 300 C166 308 140 298 138 282 Z",
    spot: [174, 278],
    fill: "url(#an-liver)",
  },
  stomach: {
    d: "M214 260 C242 252 266 266 266 292 C266 320 244 334 224 326 C210 318 212 302 222 298 C232 294 232 284 224 280 C212 276 208 266 214 260 Z",
    spot: [242, 294],
    fill: "url(#an-stomach)",
  },
  kidney: {
    parts: [
      { cx: 166, cy: 338, rx: 10, ry: 19, rotate: -14 },
      { cx: 234, cy: 338, rx: 10, ry: 19, rotate: 14 },
    ],
    spot: [234, 338],
    fill: "url(#an-kidney)",
  },
};

const SILHOUETTE = [
  "M150 470 C140 520 142 572 148 606 L184 608 C190 560 196 500 198 466 Z",
  "M150 600 L184 600 L184 640 L148 640 Z",
  "M148 636 C142 670 146 714 156 750 L170 752 C176 716 180 672 182 636 Z",
  "M88 268 C76 298 74 328 80 354 L106 354 C110 326 110 296 108 264 Z",
  "M80 356 C72 386 66 420 62 448 L90 452 C96 422 102 390 106 356 Z",
  "M112 180 C92 182 76 200 74 228 C74 246 80 260 88 266 C100 250 112 228 126 206 Z",
  "M180 152 L112 180 L128 194 L200 172 Z",
];

function Mirror({ children }) {
  return (
    <>
      <g>{children}</g>
      <g transform="translate(400 0) scale(-1 1)">{children}</g>
    </>
  );
}

function Muscle({ d, tone = "an-m", opacity = 0.32 }) {
  return (
    <g>
      <path d={d} fill={`url(#${tone})`} stroke="#6e2220" strokeOpacity="0.55" strokeWidth="1.1" strokeLinejoin="round" />
      <path d={d} fill="url(#an-fibers)" opacity={opacity} />
      <path d={d} fill="url(#an-sheen)" />
    </g>
  );
}

function Bone({ d, width }) {
  if (width) return <path d={d} fill="none" stroke="#efe3cf" strokeWidth={width} strokeLinecap="round" />;
  return <path d={d} fill="url(#an-bone)" stroke="#bfa98a" strokeWidth="1" strokeLinejoin="round" />;
}

export function AnatomyDefs() {
  return (
    <defs>
      <linearGradient id="an-m" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#ea8a78" />
        <stop offset="55%" stopColor="#cd5a4d" />
        <stop offset="100%" stopColor="#a8392f" />
      </linearGradient>
      <linearGradient id="an-md" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#d4695a" />
        <stop offset="100%" stopColor="#8f2c29" />
      </linearGradient>
      <linearGradient id="an-ml" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#f2a08e" />
        <stop offset="100%" stopColor="#d1685a" />
      </linearGradient>
      <linearGradient id="an-sheen" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stopColor="#3a0b0b" stopOpacity="0.28" />
        <stop offset="40%" stopColor="#ffffff" stopOpacity="0.16" />
        <stop offset="100%" stopColor="#3a0b0b" stopOpacity="0.22" />
      </linearGradient>
      <pattern id="an-fibers" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(72)">
        <path d="M0 3 H6" stroke="#5a1210" strokeWidth="0.9" />
      </pattern>
      <linearGradient id="an-skin" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#f6dccb" />
        <stop offset="100%" stopColor="#d9a98e" />
      </linearGradient>
      <linearGradient id="an-bone" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#f8f0e2" />
        <stop offset="100%" stopColor="#d8c6a8" />
      </linearGradient>
      <radialGradient id="an-cavity" cx="50%" cy="40%" r="70%">
        <stop offset="0%" stopColor="#e7aaa0" />
        <stop offset="100%" stopColor="#b9655c" />
      </radialGradient>
      <linearGradient id="an-liver" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#b25444" />
        <stop offset="100%" stopColor="#6e2b25" />
      </linearGradient>
      <linearGradient id="an-stomach" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#f0a99f" />
        <stop offset="100%" stopColor="#c26a62" />
      </linearGradient>
      <linearGradient id="an-kidney" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#a1414a" />
        <stop offset="100%" stopColor="#5f1f2a" />
      </linearGradient>
      <radialGradient id="an-floor" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stopColor="#0f172a" stopOpacity="0.28" />
        <stop offset="100%" stopColor="#0f172a" stopOpacity="0" />
      </radialGradient>
      <filter id="an-soft" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="1.2" />
      </filter>
    </defs>
  );
}

export default function AnatomyFigure() {
  return (
    <g>
      <ellipse cx="200" cy="790" rx="120" ry="12" fill="url(#an-floor)" />

      <g fill="#b6483f" stroke="#b6483f" strokeWidth="9" strokeLinejoin="round">
        <Mirror>
          {SILHOUETTE.map((d) => (
            <path key={d} d={d} />
          ))}
        </Mirror>
        <path d="M126 186 C126 250 128 340 140 396 L160 442 L240 442 L260 396 C272 340 274 250 274 186 C250 168 150 168 126 186 Z" />
      </g>

      <Mirror>
        <Muscle d="M150 470 C140 520 142 572 148 606 L166 610 C164 560 164 510 170 462 Z" tone="an-md" />
        <Muscle d="M172 462 C170 520 168 572 170 610 L184 608 C190 560 196 500 198 466 Z" tone="an-ml" />
        <Muscle d="M170 448 C176 452 190 456 198 462 L170 466 C158 462 154 452 158 442 Z" tone="an-md" />
        <Bone d="M170 608 C160 610 158 626 164 636 C170 642 180 638 182 626 C184 614 178 606 170 608 Z" />
        <Muscle d="M148 636 C142 670 146 714 156 750 L170 752 C176 716 180 672 182 636 C172 628 158 628 148 636 Z" tone="an-md" />
        <Muscle d="M168 644 C168 694 172 724 178 750 L186 748 C190 702 192 664 188 640 Z" tone="an-m" />
        <path d="M154 750 L150 774 C148 786 162 790 178 788 C188 786 188 776 182 770 L178 750 Z" fill="url(#an-skin)" stroke="#a8795e" strokeWidth="1" />
      </Mirror>

      <Mirror>
        <Muscle d="M88 268 C76 298 74 328 80 354 C88 358 100 358 106 354 C110 326 110 296 108 264 C102 254 94 256 88 268 Z" tone="an-ml" />
        <Muscle d="M80 356 C72 386 66 420 62 448 C70 454 82 456 90 452 C96 422 102 390 106 356 Z" tone="an-md" />
        <path d="M62 448 C56 464 54 484 56 504 C60 516 70 518 76 508 C82 488 88 468 90 452 Z" fill="url(#an-skin)" stroke="#a8795e" strokeWidth="1" />
        <path d="M60 492 L58 506 M66 496 L65 512 M72 494 L72 508" stroke="#a8795e" strokeWidth="1" fill="none" />
      </Mirror>

      <path
        d="M152 262 C146 302 148 362 158 414 C164 424 236 424 242 414 C252 362 254 302 248 262 Z"
        fill="url(#an-cavity)"
        stroke="#8f4038"
        strokeWidth="1.2"
      />
      <path
        d="M152 332 L152 402 Q152 414 164 414 L236 414 Q248 414 248 402 L248 332"
        fill="none"
        stroke="#9d4f45"
        strokeWidth="14"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M152 332 L152 402 Q152 414 164 414 L236 414 Q248 414 248 402 L248 332"
        fill="none"
        stroke="#d98d82"
        strokeWidth="10"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M168 346 Q200 334 232 346 Q244 360 206 360 Q164 360 166 374 Q170 388 206 386 Q240 384 238 398 Q232 408 200 406 Q170 406 168 398"
        fill="none"
        stroke="#a85a50"
        strokeWidth="11"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M168 346 Q200 334 232 346 Q244 360 206 360 Q164 360 166 374 Q170 388 206 386 Q240 384 238 398 Q232 408 200 406 Q170 406 168 398"
        fill="none"
        stroke="#f0b0a6"
        strokeWidth="7.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />

      <Mirror>
        <Bone d="M140 398 C132 414 138 432 156 440 L170 434 C160 424 156 412 158 402 Z" />
        <Muscle d="M170 414 L198 414 L198 468 C184 466 172 458 166 446 Z" tone="an-ml" />
        <Muscle d="M134 250 C126 290 126 342 138 394 C146 398 154 396 158 392 C150 342 150 292 154 258 C146 258 140 256 134 250 Z" tone="an-md" />
      </Mirror>

      <path d="M198 258 L202 258 L202 292 L200 300 L198 292 Z" fill="url(#an-bone)" stroke="#bfa98a" strokeWidth="0.8" />
      {[0, 1, 2, 3].map((i) => (
        <g key={i}>
          <Mirror>
            <path d={`M198 ${258 + i * 11} Q166 ${262 + i * 11} 144 ${284 + i * 10}`} fill="none" stroke="#a58c6b" strokeWidth="6.5" strokeLinecap="round" opacity="0.55" transform="translate(0 2)" />
            <path d={`M198 ${258 + i * 11} Q166 ${262 + i * 11} 144 ${284 + i * 10}`} fill="none" stroke="url(#an-bone)" strokeWidth="5.5" strokeLinecap="round" />
          </Mirror>
        </g>
      ))}

      {Object.entries(ORGAN_SHAPES).map(([key, shape]) => (
        <g key={key}>
          {shape.parts ? (
            shape.parts.map((part, index) => (
              <g key={index} transform={`rotate(${part.rotate} ${part.cx} ${part.cy})`}>
                <ellipse cx={part.cx} cy={part.cy} rx={part.rx} ry={part.ry} fill={shape.fill} stroke="#4b1620" strokeWidth="1.2" />
                <ellipse cx={part.cx - 3} cy={part.cy - 6} rx={3} ry={7} fill="#fff" opacity="0.18" />
              </g>
            ))
          ) : (
            <>
              <path d={shape.d} fill={shape.fill} stroke="#4b1620" strokeOpacity="0.7" strokeWidth="1.2" strokeLinejoin="round" />
              <path d={shape.d} fill="url(#an-sheen)" opacity="0.7" />
            </>
          )}
        </g>
      ))}

      <Mirror>
        <Muscle d="M198 178 C176 178 150 186 134 200 C126 216 132 240 150 256 C168 264 186 266 198 264 Z" tone="an-m" opacity={0.38} />
        <Muscle d="M180 152 C156 156 132 166 112 180 L128 194 C150 182 176 174 200 172 L200 160 Z" tone="an-md" />
        <Muscle d="M112 180 C92 182 76 200 74 228 C74 246 80 260 88 266 C100 250 112 228 126 206 C132 194 130 186 124 184 Z" tone="an-ml" />
        <path d="M198 174 C176 174 150 178 128 190" fill="none" stroke="#efe3cf" strokeWidth="5" strokeLinecap="round" />
        <path d="M170 116 C176 134 188 152 200 172 L190 176 C178 158 168 136 164 118 Z" fill="url(#an-md)" stroke="#6e2220" strokeOpacity="0.5" strokeWidth="1" />
      </Mirror>

      <Mirror>
        <path d="M200 14 C178 14 158 30 156 60 C155 76 157 92 162 106 C167 120 178 134 200 140 Z" fill="url(#an-skin)" />
        <path d="M200 14 C178 14 158 30 156 60 C155 76 157 92 162 106 C167 120 178 134 200 140" fill="none" stroke="#a8795e" strokeWidth="1" />
        <path d="M178 128 L178 150 L200 160 L200 138 Z" fill="url(#an-skin)" opacity="0.9" />
        <ellipse cx="155" cy="78" rx="5" ry="11" fill="url(#an-skin)" stroke="#a8795e" strokeWidth="1" />
        <ellipse cx="184" cy="77" rx="7" ry="3" fill="#4a2e22" />
        <path d="M173 67 Q184 61 195 66" fill="none" stroke="#7a5642" strokeWidth="2.4" strokeLinecap="round" />
        <path d="M164 92 Q170 112 188 120" fill="none" stroke="#c18f76" strokeWidth="1.2" opacity="0.7" />
      </Mirror>
      <path d="M194 96 Q200 106 206 96" fill="none" stroke="#b98369" strokeWidth="2" strokeLinecap="round" />
      <path d="M200 80 V98" stroke="#c9967c" strokeWidth="1.6" opacity="0.8" />
      <path d="M188 117 Q200 123 212 117" fill="none" stroke="#a35a4e" strokeWidth="2.6" strokeLinecap="round" />
      <path d="M192 130 Q200 134 208 130" fill="none" stroke="#c18f76" strokeWidth="1.2" />
    </g>
  );
}
