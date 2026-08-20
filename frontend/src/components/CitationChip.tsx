import { Link } from "@/i18n/navigation";
import type { Citation } from "@/lib/types";
import { AuthorityBadge } from "./Chips";

export function citationHref(c: Citation): string {
  const bbox = c.bbox.join(",");
  return `/document/${c.document_id}?page=${c.page}&bbox=${bbox}&chunk=${c.chunk_id}`;
}

export function CitationChip({ citation, sectionLabel }: { citation: Citation; sectionLabel?: string }) {
  return (
    <Link
      href={citationHref(citation)}
      className="group flex flex-col gap-1 rounded-md border border-hairline bg-surface-raised p-2.5 transition hover:border-accent hover:bg-accent-wash"
    >
      <div className="flex items-center gap-1.5">
        <AuthorityBadge>{citation.authority}</AuthorityBadge>
        <span className="truncate text-[11px] text-ink-muted">{citation.section}</span>
      </div>
      <p className="text-[12px] leading-snug text-ink-secondary line-clamp-2">
        {citation.quoted_text}
      </p>
      <span className="text-[11px] font-medium text-accent opacity-0 transition group-hover:opacity-100">
        {sectionLabel ?? "View source →"}
      </span>
    </Link>
  );
}
