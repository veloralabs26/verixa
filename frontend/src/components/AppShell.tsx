"use client";

import { usePathname, useRouter } from "@/i18n/navigation";
import { useLocale, useTranslations } from "next-intl";
import type { ReactNode } from "react";

const NAV_ITEMS = [
  { href: "/overview", key: "overview" },
  { href: "/pipeline", key: "pipeline" },
  { href: "/matrix", key: "matrix" },
  { href: "/corpus", key: "corpus" },
  { href: "/gaps", key: "gaps" },
  { href: "/scenarios", key: "scenarios" },
] as const;

function BrandMark() {
  return (
    <svg width="26" height="26" viewBox="0 0 26 26" aria-hidden>
      <rect x="1" y="1" width="24" height="24" rx="6" fill="var(--ink)" />
      <path
        d="M7 8 L13 18 L19 8"
        fill="none"
        stroke="var(--surface)"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const t = useTranslations();
  const pathname = usePathname();
  const router = useRouter();
  const locale = useLocale();

  function switchLocale(next: string) {
    router.replace(pathname, { locale: next });
  }

  return (
    <div className="flex min-h-screen">
      <aside className="sticky top-0 flex h-screen w-[220px] shrink-0 flex-col border-e border-hairline bg-surface-raised">
        <div className="flex items-center gap-2 border-b border-hairline px-4 py-4">
          <BrandMark />
          <div className="leading-tight">
            <div className="text-[13px] font-semibold tracking-wide">{t("nav.brand")}</div>
            <div className="text-[10px] text-ink-muted">{t("nav.tagline")}</div>
          </div>
        </div>

        <nav className="flex flex-1 flex-col gap-0.5 px-2 py-3">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(item.href + "/");
            return (
              <a
                key={item.href}
                href={`/${locale}${item.href}`}
                className={`rounded-md px-3 py-2 text-[13px] font-medium transition ${
                  active
                    ? "bg-accent-wash text-accent"
                    : "text-ink-secondary hover:bg-surface-sunken"
                }`}
              >
                {t(`nav.${item.key}`)}
              </a>
            );
          })}
        </nav>

        <div className="border-t border-hairline px-3 py-3 text-[11px] text-ink-muted">
          <div className="font-medium text-ink-secondary">{t("nav.system")}</div>
          <div>{t("nav.workspace")}</div>
        </div>
      </aside>

      <div className="flex min-h-screen flex-1 flex-col">
        <header className="sticky top-0 z-20 flex h-14 items-center justify-between border-b border-hairline bg-surface/90 px-6 backdrop-blur">
          <div className="text-[12px] text-ink-muted">
            {t("nav.workspace")} <span className="mx-1.5 text-hairline">/</span>{" "}
            <span className="text-ink-secondary">{t("nav.system")}</span>
          </div>
          <div className="flex items-center gap-1 rounded-full border border-hairline bg-surface-raised p-0.5">
            {(["en", "ar"] as const).map((l) => (
              <button
                key={l}
                onClick={() => switchLocale(l)}
                className={`rounded-full px-3 py-1 text-[12px] font-medium transition ${
                  locale === l
                    ? "bg-ink text-surface"
                    : "text-ink-secondary hover:bg-surface-sunken"
                }`}
              >
                {l === "en" ? "EN" : "AR"}
              </button>
            ))}
          </div>
        </header>
        <main className="flex-1 bg-page">{children}</main>
      </div>
    </div>
  );
}
