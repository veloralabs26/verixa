"use client";

import { useMemo, useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import type { GapFinding, GapsResponse, Locale } from "@/lib/types";
import { localized } from "@/lib/format";
import { SeverityChip } from "@/components/Chips";
import { CitationChip } from "@/components/CitationChip";

const TYPES = ["standards", "policy", "implementation"] as const;

function FindingCard({ f }: { f: GapFinding }) {
  const t = useTranslations();
  const locale = useLocale() as Locale;
  return (
    <div className="rounded-lg border border-hairline bg-surface-raised p-4">
      <div className="flex flex-wrap items-center gap-2">
        <SeverityChip severity={f.severity} label={t(`severity.${f.severity}`)} />
        <span className="text-[12px] font-medium text-ink-secondary">
          {localized(locale, f.dimension.name, f.dimension.name_ar)}
        </span>
        <span className="text-[11px] text-ink-muted">
          · {f.node.id} {localized(locale, f.node.name, f.node.name_ar)}
        </span>
      </div>

      <div className="mt-2 rounded-md border border-dashed border-hairline bg-surface-sunken px-3 py-2">
        <div className="text-[10.5px] font-semibold uppercase tracking-wide text-ink-muted">
          {t("gaps.severityExplained")}
        </div>
        <p className="mt-0.5 text-[12px] leading-relaxed text-ink-secondary">
          {f.severity_explanation}
        </p>
      </div>

      {f.citations.length > 0 && (
        <div className="mt-3 flex flex-col gap-2">
          {f.citations.slice(0, 3).map((c) => (
            <CitationChip key={c.chunk_id} citation={c} />
          ))}
        </div>
      )}

      <div className="mt-3 text-[12px] leading-relaxed text-ink-secondary">
        <span className="font-semibold text-ink-muted">{t("gaps.remediation")}: </span>
        {f.remediation}
      </div>
    </div>
  );
}

export function GapsClient({ data }: { data: GapsResponse }) {
  const t = useTranslations();
  const [filter, setFilter] = useState<(typeof TYPES)[number] | "all">("all");

  const visible = useMemo(() => {
    if (filter === "all") return TYPES.flatMap((ty) => data.grouped[ty]);
    return data.grouped[filter];
  }, [filter, data]);

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <button
          onClick={() => setFilter("all")}
          className={`rounded-full border px-3 py-1 text-[12px] font-medium transition ${
            filter === "all"
              ? "border-ink bg-ink text-surface"
              : "border-hairline text-ink-secondary hover:bg-surface-sunken"
          }`}
        >
          {t("common.all")} ({data.total})
        </button>
        {TYPES.map((ty) => (
          <button
            key={ty}
            onClick={() => setFilter(ty)}
            className={`rounded-full border px-3 py-1 text-[12px] font-medium transition ${
              filter === ty
                ? "border-ink bg-ink text-surface"
                : "border-hairline text-ink-secondary hover:bg-surface-sunken"
            }`}
          >
            {t(`gapType.${ty}`)} ({data.by_type_counts[ty] ?? 0})
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
        {visible.map((f) => (
          <FindingCard key={f.id} f={f} />
        ))}
      </div>
    </div>
  );
}
