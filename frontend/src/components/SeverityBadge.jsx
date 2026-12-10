const LABELS = { major: "Major", moderate: "Moderate", minor: "Minor" };

export default function SeverityBadge({ level }) {
  return (
    <span className={`sev-badge sev-${level}`}>
      <span className="sev-dot" />
      {LABELS[level]}
    </span>
  );
}
