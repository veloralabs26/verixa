import type { Locale } from "./types";

export function pct(n: number): string {
  return `${Math.round(n * 100)}%`;
}

export function pct100(n: number): string {
  return `${Math.round(n)}%`;
}

export function localized(
  locale: Locale,
  en: string | undefined,
  ar: string | undefined
): string {
  if (locale === "ar") return ar || en || "";
  return en || ar || "";
}

/**
 * Translate a raw assessment band enum value ("not_ready", "conditional",
 * "ready_with_controls", "ready") into the locale's display label, falling
 * back to a humanized version of the raw value for any band the message
 * catalog hasn't been updated for yet (defensive — should not happen for
 * the four bands the backend actually returns).
 */
export function bandLabel(t: (key: string) => string, band: string): string {
  try {
    const label = t(`common.bandLabel.${band}`);
    if (label && !label.startsWith("common.bandLabel.")) return label;
  } catch {
    // fall through to the humanized fallback below
  }
  return band.replace(/_/g, " ");
}

export function bandColor(band: string): string {
  const b = band.toLowerCase();
  if (b.includes("advanced") || b.includes("ready") || b === "high") return "var(--status-met)";
  if (b.includes("emerging") || b.includes("moderate") || b === "medium") return "var(--status-partial)";
  if (b.includes("initial") || b.includes("low") || b.includes("not")) return "var(--status-unmet)";
  return "var(--accent)";
}
