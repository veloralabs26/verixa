import { getTranslations } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { api } from "@/lib/api";
import type { Locale } from "@/lib/types";
import { localized } from "@/lib/format";
import { AuthorityBadge } from "@/components/Chips";

export default async function CorpusPage({
  params,
}: {
  params: Promise<{ locale: Locale }>;
}) {
  const { locale } = await params;
  const t = await getTranslations();
  const [documents, coverage] = await Promise.all([api.documents(), api.coverage()]);

  const allDims = coverage.rows;

  return (
    <div className="mx-auto max-w-6xl px-8 py-10">
      <h1 className="text-[24px] font-semibold">{t("corpus.title")}</h1>
      <p className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-secondary">
        {t("corpus.subtitle")}
      </p>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-[1fr_320px]">
        <div className="flex flex-col gap-3">
          {documents.documents.map((doc) => (
            <Link
              key={doc.id}
              href={`/document/${doc.id}`}
              className="rounded-xl border border-hairline bg-surface-raised p-4 transition hover:border-accent hover:shadow-sm"
            >
              <div className="flex flex-wrap items-center gap-2">
                <AuthorityBadge>{doc.authority}</AuthorityBadge>
                <span className="rounded bg-surface-sunken px-1.5 py-0.5 text-[10px] font-medium text-ink-secondary">
                  {doc.doc_type}
                </span>
                <span className="text-[11px] text-ink-muted">{doc.year}</span>
                <span className="ms-auto text-[11px] text-ink-muted">
                  {doc.provision_count} {t("corpus.provisions")}
                </span>
              </div>
              <div className="mt-2 text-[14px] font-medium leading-snug">
                {localized(locale, doc.title, doc.title_ar)}
              </div>
              <div className="mt-1 text-[11.5px] text-ink-muted">{doc.publisher}</div>

              <div className="mt-3 flex flex-wrap gap-1">
                {allDims.map((d) => {
                  const has = doc.dimension_pips.includes(d.dimension);
                  return (
                    <span
                      key={d.dimension}
                      title={localized(locale, d.name, d.name_ar)}
                      className="h-2 w-2 rounded-full"
                      style={{
                        background: has ? "var(--accent)" : "var(--grid)",
                      }}
                    />
                  );
                })}
              </div>
            </Link>
          ))}
        </div>

        <div className="h-fit rounded-xl border border-hairline bg-surface-raised p-5">
          <div className="text-[13px] font-semibold">{t("corpus.coveragePanel")}</div>
          <div className="mt-3 flex flex-col gap-2">
            {coverage.rows.map((r) => (
              <div key={r.dimension} className="flex items-center gap-2">
                <span className="flex-1 truncate text-[12px] text-ink-secondary">
                  {localized(locale, r.name, r.name_ar)}
                </span>
                <span
                  className="shrink-0 rounded-full px-2 py-0.5 text-[10px] font-semibold"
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
                  {r.status === "gap"
                    ? t("corpus.gap")
                    : r.status === "partial"
                    ? t("corpus.partial")
                    : t("corpus.covered")}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
