import { getTranslations } from "next-intl/server";
import { api } from "@/lib/api";
import { GapsClient } from "@/components/gaps/GapsClient";

export default async function GapsPage() {
  const t = await getTranslations();
  const gaps = await api.gaps();

  return (
    <div className="mx-auto max-w-6xl px-8 py-10">
      <h1 className="text-[24px] font-semibold">{t("gaps.title")}</h1>
      <p className="mt-1 max-w-2xl text-[13px] leading-relaxed text-ink-secondary">
        {t("gaps.subtitle")}
      </p>

      <div className="mt-6">
        <GapsClient data={gaps} />
      </div>
    </div>
  );
}
