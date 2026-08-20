"use client";

import { useEffect, useRef, useState } from "react";
import { useTranslations } from "next-intl";
import { bboxToCanvasRect } from "@/lib/pdfCoords";

export function PdfViewer({
  fileUrl,
  page,
  bbox,
}: {
  fileUrl: string;
  page: number;
  bbox?: [number, number, number, number];
}) {
  const t = useTranslations();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [rect, setRect] = useState<ReturnType<typeof bboxToCanvasRect> | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [pageCount, setPageCount] = useState<number | null>(null);
  const bboxKey = bbox ? bbox.join(",") : "";

  useEffect(() => {
    let cancelled = false;
    let renderTask: { cancel: () => void } | null = null;

    async function run() {
      setStatus("loading");
      try {
        const pdfjs = await import("pdfjs-dist");
        pdfjs.GlobalWorkerOptions.workerSrc = new URL(
          "pdfjs-dist/build/pdf.worker.min.mjs",
          import.meta.url
        ).toString();

        const loadingTask = pdfjs.getDocument({ url: fileUrl });
        const pdf = await loadingTask.promise;
        if (cancelled) return;
        setPageCount(pdf.numPages);

        const pageNum = Math.min(Math.max(page, 1), pdf.numPages);
        const pdfPage = await pdf.getPage(pageNum);
        if (cancelled) return;

        const unscaledViewport = pdfPage.getViewport({ scale: 1 });
        const containerWidth = containerRef.current?.clientWidth ?? 800;
        const scale = Math.min(1.6, containerWidth / unscaledViewport.width);
        const viewport = pdfPage.getViewport({ scale });

        const canvas = canvasRef.current;
        if (!canvas) return;
        const context = canvas.getContext("2d");
        if (!context) return;
        canvas.width = viewport.width;
        canvas.height = viewport.height;
        canvas.style.width = `${viewport.width}px`;
        canvas.style.height = `${viewport.height}px`;

        const task = pdfPage.render({ canvasContext: context, viewport });
        renderTask = task;
        await task.promise;
        if (cancelled) return;

        if (bbox) {
          setRect(bboxToCanvasRect(bbox, unscaledViewport.height, scale));
        } else {
          setRect(null);
        }

        setStatus("ready");
      } catch (err) {
        console.error(err);
        if (!cancelled) setStatus("error");
      }
    }

    run();
    return () => {
      cancelled = true;
      renderTask?.cancel();
    };
    // bboxKey is a derived string of the bbox tuple, used instead of the raw
    // array/elements so this effect only re-runs when the bbox actually
    // changes (avoids array-identity churn and the associated lint warning).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [fileUrl, page, bboxKey]);

  return (
    <div ref={containerRef} className="w-full">
      {status === "loading" && (
        <div className="flex h-[600px] items-center justify-center rounded-lg border border-hairline bg-surface-sunken text-[13px] text-ink-muted">
          {t("document.loadingPdf")}
        </div>
      )}
      {status === "error" && (
        <div className="flex h-[600px] items-center justify-center rounded-lg border border-hairline bg-surface-sunken text-[13px] text-status-unmet">
          {t("common.error")}
        </div>
      )}
      <div
        className="relative inline-block rounded-lg border border-hairline shadow-sm"
        style={{ display: status === "ready" ? "inline-block" : "none" }}
      >
        <canvas ref={canvasRef} />
        {rect && (
          <div
            className="pointer-events-none absolute rounded-[2px] border-2 border-[var(--sev-blocking)]"
            style={{
              left: rect.left,
              top: rect.top,
              width: rect.width,
              height: rect.height,
              background: "rgba(208, 59, 59, 0.16)",
              boxShadow: "0 0 0 9999px rgba(0,0,0,0.02)",
            }}
          />
        )}
      </div>
      {status === "ready" && pageCount && (
        <div className="mt-2 text-[11px] text-ink-muted">
          {t("common.page")} {page} / {pageCount}
        </div>
      )}
    </div>
  );
}
