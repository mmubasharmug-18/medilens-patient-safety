import { useEffect, useState } from "react";
import { avatarUrl } from "../lib/api.js";

export function initialsOf(name) {
  const words = (name || "").trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) return "?";
  if (words.length === 1) return words[0].slice(0, 2).toUpperCase();
  return (words[0][0] + words[words.length - 1][0]).toUpperCase();
}

export default function Avatar({ user, size = 44, className = "" }) {
  const version = user?.avatar_version ?? null;
  const [broken, setBroken] = useState(false);

  useEffect(() => {
    setBroken(false);
  }, [version]);

  const box = { width: size, height: size, fontSize: Math.round(size * 0.38) };

  if (version && !broken) {
    return (
      <img
        src={avatarUrl(version)}
        alt=""
        onError={() => setBroken(true)}
        style={box}
        className={`shrink-0 rounded-full border border-[var(--line)] object-cover ${className}`}
      />
    );
  }

  return (
    <span
      data-notranslate
      aria-hidden="true"
      style={box}
      className={`btn-accent grid shrink-0 select-none place-items-center !rounded-full !p-0 font-extrabold tracking-wide ${className}`}
    >
      {initialsOf(user?.name)}
    </span>
  );
}
