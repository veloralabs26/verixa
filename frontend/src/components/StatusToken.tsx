import type { CellStatus } from "@/lib/types";

const SIZE = 16;

export function StatusToken({ status, size = SIZE }: { status: CellStatus; size?: number }) {
  const s = size;
  switch (status) {
    case "met":
      return (
        <svg width={s} height={s} viewBox="0 0 16 16" aria-hidden>
          <circle cx="8" cy="8" r="6" fill="var(--status-met)" />
        </svg>
      );
    case "partial":
      return (
        <svg width={s} height={s} viewBox="0 0 16 16" aria-hidden>
          <circle cx="8" cy="8" r="6" fill="none" stroke="var(--status-partial)" strokeWidth="1.5" />
          <path d="M8 2 A6 6 0 0 1 8 14 Z" fill="var(--status-partial)" />
        </svg>
      );
    case "unmet":
      return (
        <svg width={s} height={s} viewBox="0 0 16 16" aria-hidden>
          <circle cx="8" cy="8" r="6" fill="none" stroke="var(--status-unmet)" strokeWidth="1.8" />
        </svg>
      );
    case "unknown":
      return (
        <svg width={s} height={s} viewBox="0 0 16 16" aria-hidden>
          <rect
            x="2.5"
            y="2.5"
            width="11"
            height="11"
            rx="2"
            fill="none"
            stroke="var(--status-unknown)"
            strokeWidth="1.5"
            strokeDasharray="2.5 2"
          />
        </svg>
      );
    case "na":
    default:
      return (
        <svg width={s} height={s} viewBox="0 0 16 16" aria-hidden>
          <rect x="4" y="7.2" width="8" height="1.6" rx="0.8" fill="var(--ink-muted)" opacity="0.55" />
        </svg>
      );
  }
}
