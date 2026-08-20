import { getTranslations } from "next-intl/server";
import { api } from "@/lib/api";
import { MatrixClient } from "@/components/matrix/MatrixClient";
import { bandColor, bandLabel } from "@/lib/format";

export default async function MatrixPage() {
  const t = await getTranslations();
  const assessment = await api.assessment("finetuned");

  return (
    <div className="mx-auto max-w-[1400px] px-8 py-10">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-[24px] font-semibold">{t("matrix.title")}</h1>
          <p className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-secondary">
            {t("matrix.subtitle")}
          </p>
        </div>
        <div className="text-end">
          <div className="text-[11px] text-ink-muted">{t("matrix.overallScore")}</div>
          <div className="text-[22px] font-semibold" style={{ color: bandColor(assessment.band) }}>
            {(assessment.overall_score * 100).toFixed(1)}{" "}
            <span className="text-[13px] font-normal text-ink-secondary">
              · {bandLabel(t, assessment.band)}
            </span>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <MatrixClient initial={assessment} />
      </div>
    </div>
  );
}
