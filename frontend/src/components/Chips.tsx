import type { ReactNode } from "react";

export function SeverityChip({ severity, label }: { severity: string; label: string }) {
  const color =
    severity === "blocking"
      ? "var(--sev-blocking)"
      : severity === "high"
      ? "var(--sev-high)"
      : severity === "medium"
      ? "var(--sev-medium)"
      : "var(--sev-low)";
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-[11px] font-medium"
      style={{ borderColor: color, color }}
    >
      <span className="h-1.5 w-1.5 rounded-full" style={{ background: color }} />
      {label}
    </span>
  );
}

export function AuthorityBadge({ children }: { children: ReactNode }) {
  return (
    <span className="inline-flex items-center rounded border border-hairline bg-surface-sunken px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-ink-secondary">
      {children}
    </span>
  );
}

export function GapTypeChip({ label }: { label: string }) {
  return (
    <span className="inline-flex items-center rounded-full bg-accent-wash px-2 py-0.5 text-[11px] font-medium text-accent">
      {label}
    </span>
  );
}
