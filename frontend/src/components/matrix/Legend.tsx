import { useTranslations } from "next-intl";
import { StatusToken } from "@/components/StatusToken";
import type { CellStatus } from "@/lib/types";

const STATUSES: CellStatus[] = ["met", "partial", "unmet", "unknown", "na"];

export function Legend() {
  const t = useTranslations();
  return (
    <div className="flex flex-wrap items-center gap-4 rounded-lg border border-hairline bg-surface-raised px-4 py-2.5">
      <span className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
        {t("matrix.legend")}
      </span>
      {STATUSES.map((s) => (
        <div key={s} className="flex items-center gap-1.5 text-[12px] text-ink-secondary">
          <StatusToken status={s} size={14} />
          {t(`status.${s}`)}
        </div>
      ))}
    </div>
  );
}
