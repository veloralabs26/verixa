import { getTranslations } from "next-intl/server";
import { api } from "@/lib/api";
import { PipelineCanvas } from "@/components/pipeline/PipelineCanvas";

export default async function PipelinePage() {
  const t = await getTranslations();
  const pipeline = await api.pipeline();

  return (
    <div className="mx-auto max-w-6xl px-8 py-10">
      <h1 className="text-[24px] font-semibold">{t("pipeline.title")}</h1>
      <p className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-secondary">
        {t("pipeline.subtitle")}
      </p>

      <div className="mt-8">
        <PipelineCanvas nodes={pipeline.nodes} />
      </div>
    </div>
  );
}
