import GlassCard from "./GlassCard.jsx";

export default function StatCard({ icon: Icon, label, tone = "accent", hint, children }) {
  return (
    <GlassCard interactive className="p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-[13px] font-semibold text-muted">{label}</p>
          <div className="mt-2 text-3xl font-extrabold tracking-tight">{children}</div>
        </div>
        <span className={`icon-orb tone-${tone}`}>
          <Icon size={20} strokeWidth={2.2} />
        </span>
      </div>
      <p className="mt-3 truncate text-[13px] text-muted">{hint}</p>
    </GlassCard>
  );
}
