import { getTranslations } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { api } from "@/lib/api";
import type { Locale } from "@/lib/types";
import { StatTile } from "@/components/StatTile";
import { bandColor, bandLabel, localized } from "@/lib/format";
import { StatusToken } from "@/components/StatusToken";

export default async function OverviewPage({
  params,
}: {
  params: Promise<{ locale: Locale }>;
}) {
  const { locale } = await params;
  const t = await getTranslations();
  const [assessment, coverage, documents] = await Promise.all([
    api.assessment("finetuned"),
    api.coverage(),
    api.documents(),
  ]);

  const totalCells = Object.values(assessment.status_distribution).reduce((a, b) => a + b, 0);
  const evidencedCells =
    (assessment.status_distribution.met ?? 0) +
    (assessment.status_distribution.partial ?? 0) +
    (assessment.status_distribution.unmet ?? 0);
  const coveragePct = totalCells ? Math.round((evidencedCells / totalCells) * 100) : 0;

  const links = [
    { href: "/matrix", key: "goToMatrix" },
    { href: "/pipeline", key: "goToPipeline" },
    { href: "/gaps", key: "goToGaps" },
    { href: "/corpus", key: "goToCorpus" },
  ] as const;

  return (
    <div className="mx-auto max-w-6xl px-8 py-10">
      <h1 className="text-[24px] font-semibold">{t("overview.title")}</h1>
      <p className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-secondary">
        {t("overview.subtitle")}
      </p>

      {assessment.band_override_reason && (
        <div className="mt-6 rounded-lg border border-dashed border-[var(--sev-blocking)] bg-[#fbeceb] px-4 py-3">
          <div className="flex items-center gap-2 text-[13px] font-semibold text-[var(--sev-blocking)]">
            <span className="h-2 w-2 rounded-full bg-[var(--sev-blocking)]" />
            {t("overview.overrideTitle")}
          </div>
          <p className="mt-1 text-[12px] leading-relaxed text-ink-secondary">
            {assessment.band_override_reason}
          </p>
          {assessment.band_before_override && (
            <p className="mt-1 text-[11px] text-ink-muted">
              {t("overview.overrideBefore")}:{" "}
              <span className="font-medium text-ink-secondary">
                {bandLabel(t, assessment.band_before_override)}
              </span>
            </p>
          )}
        </div>
      )}

      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatTile
          label={t("overview.readinessBand")}
          value={bandLabel(t, assessment.band)}
          sub={`${t("common.score")}: ${(assessment.overall_score * 100).toFixed(1)}`}
          accentColor={bandColor(assessment.band)}
        />
        <StatTile
          label={t("overview.blockingGaps")}
          value={assessment.blocking_gap_count}
          sub={<Link href="/gaps" className="text-accent hover:underline">{t("overview.goToGaps")} →</Link>}
          accentColor={assessment.blocking_gap_count > 0 ? "var(--sev-blocking)" : "var(--status-met)"}
        />
        <StatTile
          label={t("overview.evidenceCoverage")}
          value={`${coveragePct}%`}
          sub={`${evidencedCells} / ${totalCells} ${t("common.coverage").toLowerCase()}`}
        />
        <StatTile
          label={t("overview.corpusDocs")}
          value={documents.documents.length}
          sub={`${coverage.rows.filter((r) => r.status === "gap").length} ${t("corpus.gap").toLowerCase()}`}
        />
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-hairline bg-surface-raised p-5 lg:col-span-2">
          <div className="text-[13px] font-semibold">{t("overview.statusDistribution")}</div>
          <div className="mt-4 flex h-3 w-full overflow-hidden rounded-full bg-surface-sunken">
            {(["met", "partial", "unmet", "unknown", "na"] as const).map((s) => {
              const count = assessment.status_distribution[s] ?? 0;
              const w = totalCells ? (count / totalCells) * 100 : 0;
              const color =
                s === "met"
                  ? "var(--status-met)"
                  : s === "partial"
                  ? "var(--status-partial)"
                  : s === "unmet"
                  ? "var(--status-unmet)"
                  : s === "unknown"
                  ? "var(--status-unknown)"
                  : "var(--ink-muted)";
              return (
                <div
                  key={s}
                  style={{ width: `${w}%`, background: color, opacity: s === "na" ? 0.4 : 1 }}
                  title={`${s}: ${count}`}
                />
              );
            })}
          </div>
          <div className="mt-4 flex flex-wrap gap-4">
            {(["met", "partial", "unmet", "unknown", "na"] as const).map((s) => (
              <div key={s} className="flex items-center gap-1.5 text-[12px] text-ink-secondary">
                <StatusToken status={s} size={13} />
                {t(`status.${s}`)}
                <span className="text-ink-muted">({assessment.status_distribution[s] ?? 0})</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-hairline bg-surface-raised p-5">
          <div className="text-[13px] font-semibold">{t("overview.quickLinks")}</div>
          <div className="mt-3 flex flex-col gap-2">
            {links.map((l) => (
              <Link
                key={l.href}
                href={l.href}
                className="flex items-center justify-between rounded-md border border-hairline px-3 py-2.5 text-[13px] text-ink-secondary transition hover:border-accent hover:bg-accent-wash hover:text-accent"
              >
                {t(`overview.${l.key}`)}
                <span aria-hidden>→</span>
              </Link>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-8 rounded-xl border border-hairline bg-surface-raised p-5">
        <div className="text-[13px] font-semibold">{t("corpus.coveragePanel")}</div>
        <div className="mt-3 grid grid-cols-1 gap-1.5 sm:grid-cols-2">
          {coverage.rows.map((r) => (
            <div
              key={r.dimension}
              className="flex items-center justify-between gap-2 rounded-md px-2 py-1.5 text-[12px]"
            >
              <span className="truncate text-ink-secondary">{localized(locale, r.name, r.name_ar)}</span>
              <span
                className="shrink-0 rounded-full px-2 py-0.5 text-[10px] font-medium"
                style={{
                  color:
                    r.status === "gap"
                      ? "var(--status-unmet)"
                      : r.status === "partial"
                      ? "var(--status-partial)"
                      : "var(--status-met)",
                  background:
                    r.status === "gap"
                      ? "#fbeceb"
                      : r.status === "partial"
                      ? "#fef6e7"
                      : "#eafbea",
                }}
              >
                {r.provision_count} {t("corpus.provisions")}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
