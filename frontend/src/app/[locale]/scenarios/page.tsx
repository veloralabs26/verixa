import { getTranslations } from "next-intl/server";
import { api } from "@/lib/api";
import type { Locale } from "@/lib/types";
import { localized } from "@/lib/format";
import { CitationChip } from "@/components/CitationChip";

export default async function ScenariosPage({
  params,
}: {
  params: Promise<{ locale: Locale }>;
}) {
  const { locale } = await params;
  const t = await getTranslations();
  const { scenarios } = await api.scenarios();

  return (
    <div className="mx-auto max-w-4xl px-8 py-10">
      <h1 className="text-[24px] font-semibold">{t("scenarios.title")}</h1>
      <p className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-secondary">
        {t("scenarios.subtitle")}
      </p>

      <div className="mt-8 flex flex-col gap-10">
        {scenarios.map((s) => (
          <div key={s.id} className="rounded-xl border border-hairline bg-surface-raised p-6">
            <h2 className="text-[16px] font-semibold">{localized(locale, s.title, s.title_ar)}</h2>
            <p className="mt-1 text-[13px] leading-relaxed text-ink-secondary">
              {localized(locale, s.summary, s.summary_ar)}
            </p>

            <div className="relative mt-6 flex flex-col gap-8 ps-6">
              <div className="absolute inset-y-0 start-2 w-px bg-grid" aria-hidden />
              {s.steps.map((step, i) => (
                <div key={i} className="relative">
                  <span
                    className="absolute -start-6 top-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-ink text-[10px] font-semibold text-surface"
                    aria-hidden
                  >
                    {i + 1}
                  </span>
                  <p className="text-[13px] leading-relaxed text-ink">{step.what_happened}</p>

                  {step.triggering_policies.length > 0 && (
                    <div className="mt-3">
                      <div className="text-[10.5px] font-semibold uppercase tracking-wide text-ink-muted">
                        {t("scenarios.triggeredPolicies")}
                      </div>
                      <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                        {step.triggering_policies.map((c) => (
                          <CitationChip key={c.chunk_id} citation={c} />
                        ))}
                      </div>
                    </div>
                  )}

                  {Array.isArray(step.recommended_actions) && step.recommended_actions.length > 0 && (
                    <div className="mt-3">
                      <div className="text-[10.5px] font-semibold uppercase tracking-wide text-ink-muted">
                        {t("scenarios.recommendedActions")}
                      </div>
                      <ul className="mt-1.5 flex flex-col gap-1">
                        {step.recommended_actions.map((a, ai) => (
                          <li
                            key={ai}
                            className="flex items-start gap-2 text-[12.5px] leading-relaxed text-ink-secondary"
                          >
                            <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-accent" />
                            {typeof a === "string" ? a : localized(locale, a.text, a.text_ar)}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
