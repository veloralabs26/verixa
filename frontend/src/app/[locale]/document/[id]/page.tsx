import { getTranslations } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { api } from "@/lib/api";
import type { Locale } from "@/lib/types";
import { localized } from "@/lib/format";
import { AuthorityBadge } from "@/components/Chips";
import { PdfViewer } from "@/components/document/PdfViewer";

export default async function DocumentPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: Locale; id: string }>;
  searchParams: Promise<{ page?: string; bbox?: string; chunk?: string }>;
}) {
  const { locale, id } = await params;
  const sp = await searchParams;
  const t = await getTranslations();
  const doc = await api.document(id);

  const page = sp.page ? parseInt(sp.page, 10) : 1;
  const bbox = sp.bbox
    ? (sp.bbox.split(",").map(Number) as [number, number, number, number])
    : undefined;

  const fileUrl = api.documentFileUrl(id);

  return (
    <div className="mx-auto max-w-6xl px-8 py-10">
      <Link href="/corpus" className="text-[12px] text-accent hover:underline">
        ← {t("document.back")}
      </Link>

      <div className="mt-3 flex flex-wrap items-center gap-2">
        <AuthorityBadge>{doc.authority}</AuthorityBadge>
        <span className="rounded bg-surface-sunken px-1.5 py-0.5 text-[10px] font-medium text-ink-secondary">
          {doc.doc_type}
        </span>
        <span className="text-[11px] text-ink-muted">{doc.year}</span>
      </div>
      <h1 className="mt-2 text-[20px] font-semibold leading-snug">
        {localized(locale, doc.title, doc.title_ar)}
      </h1>
      <p className="mt-1 text-[12px] text-ink-muted">{doc.publisher}</p>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-[1fr_360px]">
        <div>
          {bbox && (
            <div className="mb-3 rounded-md border border-dashed border-[var(--sev-blocking)] bg-[#fbeceb] px-3 py-2 text-[12px] text-ink-secondary">
              {t("document.citedPassage")} — {t("common.page")} {page}
            </div>
          )}
          <PdfViewer fileUrl={fileUrl} page={page} bbox={bbox} />
        </div>

        <div className="rounded-xl border border-hairline bg-surface-raised p-5">
          <div className="text-[13px] font-semibold">{t("document.provisions")}</div>
          <div className="mt-3 flex flex-col gap-3">
            {doc.provisions.map((p, i) => (
              <div key={i} className="rounded-md border border-hairline px-3 py-2.5">
                <div className="text-[11px] font-semibold text-ink-secondary">{p.section}</div>
                <p className="mt-1 text-[12px] leading-relaxed text-ink-muted">{p.text}</p>
                <div className="mt-1.5 flex flex-wrap gap-1">
                  {p.dimensions.map((d) => (
                    <span
                      key={d}
                      className="rounded-full bg-accent-wash px-1.5 py-0.5 text-[10px] text-accent"
                    >
                      {d}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
