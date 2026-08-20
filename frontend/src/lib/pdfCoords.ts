/**
 * Convert a PDF-space bounding box (origin bottom-left, y-up, in PDF points)
 * into a CSS rectangle for an overlay positioned absolutely on top of a
 * <canvas> that was rendered at the given scale (origin top-left, y-down).
 *
 * This is the single, tested conversion point for citation highlight boxes —
 * every caller (document page, deep links, drawers) should route through it
 * rather than re-deriving the math inline.
 */
export interface PdfRect {
  left: number;
  top: number;
  width: number;
  height: number;
}

export function bboxToCanvasRect(
  bbox: [number, number, number, number],
  pageHeightPts: number,
  scale: number
): PdfRect {
  const [x0, y0, x1, y1] = bbox;
  const left = Math.min(x0, x1) * scale;
  const width = Math.abs(x1 - x0) * scale;
  // PDF y grows upward from the bottom; canvas y grows downward from the top.
  // The top edge of the box in PDF space is the larger y value (y1, assuming
  // y1 >= y0). Distance from the top of the page is (pageHeight - y1).
  const top = (pageHeightPts - Math.max(y0, y1)) * scale;
  const height = Math.abs(y1 - y0) * scale;
  return { left, top, width, height };
}
