import type { ReactNode } from "react";

export function StatTile({
  label,
  value,
  sub,
  accentColor,
}: {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  accentColor?: string;
}) {
  return (
    <div className="rounded-xl border border-hairline bg-surface-raised p-5">
      <div className="text-[11px] font-medium uppercase tracking-wide text-ink-muted">{label}</div>
      <div
        className="mt-2 text-[28px] font-semibold leading-none"
        style={accentColor ? { color: accentColor } : undefined}
      >
        {value}
      </div>
      {sub && <div className="mt-2 text-[12px] text-ink-secondary">{sub}</div>}
    </div>
  );
}
