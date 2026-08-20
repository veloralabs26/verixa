"use client";

import { useEffect, useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import { api } from "@/lib/api";
import type { EvaluateResult, Locale, MatrixRow, NodeMeta } from "@/lib/types";
import { localized } from "@/lib/format";
import { StatusToken } from "@/components/StatusToken";
import { CitationChip } from "@/components/CitationChip";

export function EvidenceWorkbench({
  row,
  node,
  onClose,
}: {
  row: MatrixRow;
  node: NodeMeta;
  onClose: () => void;
}) {
  const t = useTranslations();
  const locale = useLocale() as Locale;
  const [result, setResult] = useState<EvaluateResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [gapFiled, setGapFiled] = useState(false);

  useEffect(() => {
    let cancelled = false;
    // Resetting loading/result state when the target cell changes, before
    // kicking off the fetch for the new cell — not a derived-state loop.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setLoading(true);
    setResult(null);
    api
      .evaluate(row.dimension.id, node.id)
      .then((r) => {
        if (!cancelled) setResult(r);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [row.dimension.id, node.id]);

  const cell = row.cells[node.id];
  const isAbstain = result?.status === "no_evidence" || cell?.status === "unknown";

  return (
    <>
      <div className="fixed inset-0 z-30 bg-black/20 animate-fade-in" onClick={onClose} />
      <aside className="slide-over fixed inset-y-0 end-0 z-40 flex w-full max-w-lg flex-col border-s border-hairline bg-surface-raised shadow-xl">
        <div className="flex items-start justify-between gap-3 border-b border-hairline px-5 py-4">
          <div>
            <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
              {t("matrix.workbenchTitle")} · {node.id}
            </div>
            <div className="text-[16px] font-semibold leading-snug">
              {localized(locale, row.dimension.name, row.dimension.name_ar)}
            </div>
            <div className="mt-0.5 text-[12px] text-ink-muted">
              {localized(locale, node.name, node.name_ar)}
            </div>
          </div>
          <button
            onClick={onClose}
            className="shrink-0 rounded-md px-2 py-1 text-[13px] text-ink-muted hover:bg-surface-sunken"
          >
            {t("common.close")}
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-5 py-4">
          {loading && (
            <div className="flex items-center gap-2 text-[13px] text-ink-muted">
              {t("common.loading")}
            </div>
          )}

          {!loading && cell && (
            <div className="mb-4 flex items-center gap-2 rounded-md border border-hairline bg-surface-sunken px-3 py-2">
              <StatusToken status={cell.status} size={18} />
              <span className="text-[13px] font-medium">{t(`status.${cell.status}`)}</span>
              <span className="ms-auto text-[11px] text-ink-muted">
                {t("common.confidence")}: {Math.round((cell.confidence ?? 0) * 100)}%
              </span>
            </div>
          )}

          {!loading && isAbstain && (
            <div className="rounded-lg border border-dashed border-status-unknown bg-surface-sunken p-4">
              <div className="flex items-center gap-2">
                <StatusToken status="unknown" size={18} />
                <span className="text-[13px] font-semibold text-ink-secondary">
                  {t("matrix.noEvidence")}
                </span>
              </div>
              <p className="mt-2 text-[12px] leading-relaxed text-ink-muted">
                {result?.reason ?? t("matrix.noEvidenceHint")}
              </p>
              <button
                onClick={() => setGapFiled(true)}
                disabled={gapFiled}
                className="mt-3 rounded-md border border-hairline bg-surface-raised px-3 py-1.5 text-[12px] font-medium text-ink-secondary transition hover:border-accent hover:text-accent disabled:cursor-default disabled:border-status-met disabled:text-status-met"
              >
                {gapFiled ? `✓ ${t("matrix.gapFiled")}` : t("matrix.fileGap")}
              </button>

              {result?.nearest_evidence && result.nearest_evidence.length > 0 && (
                <div className="mt-4">
                  <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
                    {t("matrix.nearestEvidence")}
                  </div>
                  <div className="mt-2 flex flex-col gap-2">
                    {result.nearest_evidence.map((c) => (
                      <CitationChip key={c.chunk_id} citation={c} />
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {!loading && !isAbstain && cell && cell.citations.length > 0 && (
            <div>
              <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
                {t("matrix.citations")}
              </div>
              <div className="mt-2 flex flex-col gap-2">
                {cell.citations.map((c) => (
                  <CitationChip key={c.chunk_id} citation={c} />
                ))}
              </div>
            </div>
          )}

          {!loading && !isAbstain && cell && cell.rationales.length > 0 && (
            <div className="mt-5">
              <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
                {t("matrix.rationale")}
              </div>
              <div className="mt-2 flex flex-col gap-2">
                {cell.rationales.map((r, i) => (
                  <div
                    key={i}
                    className="rounded-md border border-hairline px-3 py-2 text-[12px] leading-relaxed"
                  >
                    <div className="flex items-center gap-2">
                      <StatusToken status={r.status as never} size={12} />
                      <span className="font-medium text-ink-secondary">{r.document_title}</span>
                    </div>
                    <p className="mt-1 text-ink-muted">{r.rationale}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </aside>
    </>
  );
}
