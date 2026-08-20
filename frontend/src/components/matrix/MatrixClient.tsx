"use client";

import { useEffect, useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import { api } from "@/lib/api";
import type { Assessment, Locale, MatrixRow, NodeMeta } from "@/lib/types";
import { NODE_ORDER } from "@/lib/types";
import { localized, pct100 } from "@/lib/format";
import { StatusToken } from "@/components/StatusToken";
import { Legend } from "./Legend";
import { EvidenceWorkbench } from "./EvidenceWorkbench";
import { bandColor } from "@/lib/format";

type Mode = "finetuned" | "foundation";

export function MatrixClient({ initial }: { initial: Assessment }) {
  const t = useTranslations();
  const locale = useLocale() as Locale;
  const [mode, setMode] = useState<Mode>("finetuned");
  const finetuned = initial;
  const [foundation, setFoundation] = useState<Assessment | null>(null);
  const [loadingOther, setLoadingOther] = useState(true);
  const [selected, setSelected] = useState<{ row: MatrixRow; node: NodeMeta } | null>(null);

  useEffect(() => {
    api.assessment("foundation").then((a) => {
      setFoundation(a);
      setLoadingOther(false);
    });
  }, []);

  const active = mode === "finetuned" ? finetuned : foundation ?? finetuned;
  const nodes = [...active.nodes].sort(
    (a, b) => NODE_ORDER.indexOf(a.id) - NODE_ORDER.indexOf(b.id)
  );

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <Legend />

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1 rounded-full border border-hairline bg-surface-raised p-0.5">
            {(["finetuned", "foundation"] as Mode[]).map((m) => (
              <button
                key={m}
                onClick={() => setMode(m)}
                disabled={m === "foundation" && loadingOther}
                className={`rounded-full px-3 py-1 text-[12px] font-medium transition disabled:opacity-40 ${
                  mode === m ? "bg-ink text-surface" : "text-ink-secondary hover:bg-surface-sunken"
                }`}
              >
                {t(`common.${m}`)}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-3 rounded-lg border border-hairline bg-surface-raised px-3 py-1.5">
            <div className="text-[11px] text-ink-muted">{t("common.finetuned")}</div>
            <div className="text-[14px] font-semibold" style={{ color: bandColor(finetuned.band) }}>
              {(finetuned.overall_score * 100).toFixed(1)}
            </div>
            <div className="h-4 w-px bg-hairline" />
            <div className="text-[11px] text-ink-muted">{t("common.foundation")}</div>
            <div
              className="text-[14px] font-semibold"
              style={{ color: foundation ? bandColor(foundation.band) : "var(--ink-muted)" }}
            >
              {foundation ? (foundation.overall_score * 100).toFixed(1) : "…"}
            </div>
          </div>
        </div>
      </div>

      <div className="scrollbar-thin overflow-auto rounded-xl border border-hairline bg-surface-raised">
        <table className="w-full border-collapse text-[12px]">
          <thead>
            <tr>
              <th className="sticky top-0 start-0 z-20 min-w-[240px] border-b border-e border-hairline bg-surface-raised px-3 py-2 text-start align-bottom">
                {t("matrix.dimension")}
              </th>
              {nodes.map((n) => (
                <th
                  key={n.id}
                  className="sticky top-0 z-10 w-[92px] border-b border-hairline bg-surface-raised px-2 py-2 text-center align-bottom"
                >
                  <div className="text-[11px] font-bold">{n.id}</div>
                  <div className="mt-0.5 truncate text-[10px] font-normal text-ink-muted">
                    {localized(locale, n.name, n.name_ar)}
                  </div>
                </th>
              ))}
              <th className="sticky top-0 z-10 min-w-[90px] border-b border-s border-hairline bg-surface-raised px-2 py-2 text-center align-bottom">
                {t("matrix.rowScore")}
              </th>
            </tr>
          </thead>
          <tbody>
            {active.rows.map((row, ri) => (
              <tr key={row.dimension.id} className={ri % 2 === 1 ? "bg-surface-sunken/40" : undefined}>
                <td className="sticky start-0 z-10 border-b border-e border-hairline bg-inherit px-3 py-2 align-top" style={{ height: 32 }}>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="text-[12.5px] font-medium leading-snug">
                        {localized(locale, row.dimension.name, row.dimension.name_ar)}
                      </div>
                      <div className="mt-0.5 text-[10.5px] text-ink-muted">{row.dimension.factors}</div>
                    </div>
                    <span className="shrink-0 rounded-full bg-accent-wash px-1.5 py-0.5 text-[10px] font-medium text-accent">
                      {row.weight.toFixed(2)}
                    </span>
                  </div>
                  <div className="mt-1.5 flex items-center gap-1.5">
                    <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-grid">
                      <div
                        className="h-full rounded-full bg-accent"
                        style={{ width: `${row.coverage_pct}%` }}
                      />
                    </div>
                    <span className="shrink-0 text-[10px] text-ink-muted">
                      {pct100(row.coverage_pct)}
                    </span>
                  </div>
                </td>
                {nodes.map((n) => {
                  const cell = row.cells[n.id];
                  return (
                    <td
                      key={n.id}
                      className="border-b border-hairline px-2 py-2 text-center"
                    >
                      <button
                        onClick={() => setSelected({ row, node: n })}
                        className="mx-auto flex h-8 w-8 items-center justify-center rounded-md transition hover:bg-accent-wash"
                        title={cell ? t(`status.${cell.status}`) : undefined}
                      >
                        {cell ? <StatusToken status={cell.status} /> : null}
                      </button>
                    </td>
                  );
                })}
                <td className="border-b border-s border-hairline px-2 py-2 text-center font-medium">
                  {(row.weighted_score * 100).toFixed(0)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-3 text-[11px] leading-relaxed text-ink-muted">{active.formula}</div>

      {selected && (
        <EvidenceWorkbench
          row={selected.row}
          node={selected.node}
          onClose={() => setSelected(null)}
        />
      )}
    </div>
  );
}
