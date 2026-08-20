"use client";

import { useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import { Link } from "@/i18n/navigation";
import type { Locale, PipelineNode } from "@/lib/types";
import { localized } from "@/lib/format";

const STATUS_COLORS: Record<string, string> = {
  met: "var(--status-met)",
  partial: "var(--status-partial)",
  unmet: "var(--status-unmet)",
  unknown: "var(--status-unknown)",
  na: "var(--ink-muted)",
};

function NodeCard({
  node,
  locale,
  onSelect,
}: {
  node: PipelineNode;
  locale: Locale;
  onSelect: () => void;
}) {
  const scorePct = Math.round(node.node_score * 100);
  return (
    <button
      onClick={onSelect}
      className="flex w-[118px] shrink-0 flex-col gap-1.5 rounded-lg border border-hairline bg-surface-raised p-2.5 text-start transition hover:border-accent hover:shadow-sm"
    >
      <div className="flex items-center justify-between">
        <span className="rounded bg-ink px-1.5 py-0.5 text-[10px] font-bold text-surface">
          {node.id}
        </span>
        <span className="text-[11px] font-semibold text-ink-secondary">{scorePct}%</span>
      </div>
      <div className="text-[12px] font-medium leading-snug">
        {localized(locale, node.name, node.name_ar)}
      </div>
      <div className="flex h-1.5 w-full overflow-hidden rounded-full bg-surface-sunken">
        {Object.entries(node.status_counts).map(([status, count]) => {
          const total = Object.values(node.status_counts).reduce((a, b) => a + b, 0);
          return (
            <div
              key={status}
              style={{
                width: `${(count / total) * 100}%`,
                background: STATUS_COLORS[status] ?? "var(--ink-muted)",
                opacity: status === "na" ? 0.35 : 1,
              }}
            />
          );
        })}
      </div>
    </button>
  );
}

export function PipelineCanvas({ nodes }: { nodes: PipelineNode[] }) {
  const t = useTranslations();
  const locale = useLocale() as Locale;
  const [active, setActive] = useState<PipelineNode | null>(null);

  return (
    <div>
      <div className="rounded-xl border border-hairline bg-surface-raised p-4">
        <div className="mb-2 flex items-center justify-between">
          <span className="text-[12px] font-semibold text-ink-secondary">
            {t("pipeline.orchestrator")}
          </span>
          <span className="max-w-md truncate text-end text-[11px] text-ink-muted">
            {t("pipeline.orchestratorDesc")}
          </span>
        </div>
        <div className="h-2 rounded-md border border-dashed border-accent/50 bg-accent-wash" />
      </div>

      <div className="scrollbar-thin mt-4 flex items-center gap-2 overflow-x-auto pb-2">
        {nodes.map((node, i) => (
          <div key={node.id} className="flex items-center gap-2">
            <NodeCard node={node} locale={locale} onSelect={() => setActive(node)} />
            {i < nodes.length - 1 && (
              <svg width="16" height="12" viewBox="0 0 20 12" className="shrink-0 text-ink-muted rtl:-scale-x-100" aria-hidden>
                <line x1="0" y1="6" x2="15" y2="6" stroke="currentColor" strokeWidth="1.5" />
                <path d="M12 2 L17 6 L12 10" fill="none" stroke="currentColor" strokeWidth="1.5" />
              </svg>
            )}
          </div>
        ))}
      </div>

      <div className="mt-4 rounded-xl border border-hairline bg-surface-raised p-4">
        <div className="mb-2 flex items-center justify-between">
          <span className="text-[12px] font-semibold text-ink-secondary">{t("pipeline.sandbox")}</span>
          <span className="max-w-md truncate text-end text-[11px] text-ink-muted">
            {t("pipeline.sandboxDesc")}
          </span>
        </div>
        <div className="h-2 rounded-md border border-dashed border-grid bg-surface-sunken" />
      </div>

      {active && (
        <>
          <div
            className="fixed inset-0 z-30 bg-black/20 animate-fade-in"
            onClick={() => setActive(null)}
          />
          <aside className="slide-over fixed inset-y-0 end-0 z-40 flex w-full max-w-md flex-col border-s border-hairline bg-surface-raised shadow-xl">
            <div className="flex items-center justify-between border-b border-hairline px-5 py-4">
              <div>
                <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
                  {active.id}
                </div>
                <div className="text-[16px] font-semibold">
                  {localized(locale, active.name, active.name_ar)}
                </div>
              </div>
              <button
                onClick={() => setActive(null)}
                className="rounded-md px-2 py-1 text-[13px] text-ink-muted hover:bg-surface-sunken"
              >
                {t("common.close")}
              </button>
            </div>
            <div className="flex-1 overflow-y-auto px-5 py-4">
              <p className="text-[13px] leading-relaxed text-ink-secondary">
                {localized(locale, active.desc, active.desc_ar)}
              </p>

              <div className="mt-5">
                <div className="text-[12px] font-semibold text-ink-secondary">
                  {t("pipeline.nodeReadiness")}
                </div>
                <div className="mt-1 text-[24px] font-semibold">
                  {Math.round(active.node_score * 100)}%
                </div>
              </div>

              <div className="mt-5">
                <div className="text-[12px] font-semibold text-ink-secondary">
                  {t("pipeline.statusBreakdown")}
                </div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {Object.entries(active.status_counts).map(([status, count]) => (
                    <span
                      key={status}
                      className="inline-flex items-center gap-1.5 rounded-full border border-hairline px-2 py-1 text-[11px]"
                    >
                      <span
                        className="h-2 w-2 rounded-full"
                        style={{ background: STATUS_COLORS[status] ?? "var(--ink-muted)" }}
                      />
                      {t(`status.${status}`)}
                      <span className="text-ink-muted">{count}</span>
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-5">
                <div className="text-[12px] font-semibold text-ink-secondary">
                  {t("pipeline.mappedDocs")}
                </div>
                <div className="mt-2 flex flex-col gap-1.5">
                  {active.mapped_documents.map((docId) => (
                    <Link
                      key={docId}
                      href={`/document/${docId}`}
                      className="rounded-md border border-hairline px-3 py-2 text-[12px] text-ink-secondary transition hover:border-accent hover:bg-accent-wash hover:text-accent"
                    >
                      {docId}
                    </Link>
                  ))}
                </div>
              </div>
            </div>
          </aside>
        </>
      )}
    </div>
  );
}
