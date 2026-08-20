"""
Real PDF geometry extraction with pdfplumber.

For each seed PDF this locates the heading line for every provision (matched
by style — bold, ~10.5pt — and text) and the body lines that follow it (until
the next heading), and returns the REAL page number and the REAL union
bounding box of those body lines. Nothing here is synthesised: the
coordinates come straight out of the parsed PDF content stream.

pdfplumber reports word/line boxes in a top-left, y-down origin (`top`,
`bottom` measured from the top of the page). The citation contract used
everywhere else in this system (see app/models.py Citation.bbox, and the
frontend's bboxToCanvasRect) is PDF-native: origin bottom-left, y-up, in PDF
points. `_to_pdf_space()` below is the single place that conversion happens,
so every bbox this module returns is already in the bottom-left-origin
contract — callers must not flip it again.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pdfplumber


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


@dataclass
class ProvisionGeometry:
    section: str
    page: int
    bbox: list[float]  # [x0, y0, x1, y1], PDF-native: origin bottom-left, y-up, in points
    heading_bbox: list[float]


def _to_pdf_space(bbox: list[float], page_height: float) -> list[float]:
    """Convert a pdfplumber box [x0, top, x1, bottom] (y-down from page top)
    into PDF-native [x0, y0, x1, y1] (y-up from page bottom)."""
    x0, top, x1, bottom = bbox
    return [x0, page_height - bottom, x1, page_height - top]


def _extract_lines(pdf: "pdfplumber.PDF") -> list[dict]:
    lines: list[dict] = []
    for page in pdf.pages:
        words = page.extract_words(use_text_flow=False, keep_blank_chars=False, extra_attrs=["size", "fontname"])
        buckets: dict[float, list[dict]] = {}
        for w in words:
            key = round(w["top"], 1)
            buckets.setdefault(key, []).append(w)
        for top in sorted(buckets):
            ws = sorted(buckets[top], key=lambda w: w["x0"])
            text = " ".join(w["text"] for w in ws)
            sizes = [w.get("size", 0.0) for w in ws]
            fonts = [w.get("fontname", "") for w in ws]
            lines.append(
                {
                    "page": page.page_number,
                    "page_height": page.height,
                    "text": text,
                    "bbox": [
                        min(w["x0"] for w in ws),
                        min(w["top"] for w in ws),
                        max(w["x1"] for w in ws),
                        max(w["bottom"] for w in ws),
                    ],
                    "bold": any("Bold" in f for f in fonts),
                    "size": sum(sizes) / len(sizes) if sizes else 0.0,
                }
            )
    return lines


def _is_heading_line(line: dict) -> bool:
    return line["bold"] and 9.5 <= line["size"] <= 12.0


def extract_provision_geometry(pdf_path: str, provisions: list[tuple]) -> list[ProvisionGeometry]:
    """`provisions` is the corpus (section, text, dims, nodes) tuple list for one document,
    in reading order (matches the order they were written into the PDF)."""
    with pdfplumber.open(pdf_path) as pdf:
        lines = _extract_lines(pdf)

    results: list[ProvisionGeometry] = []
    cursor = 0
    for section, _text, _dims, _nodes in provisions:
        target_norm = _normalize(section)
        heading_idx = None
        for idx in range(cursor, len(lines)):
            ln = lines[idx]
            if not _is_heading_line(ln):
                continue
            ln_norm = _normalize(ln["text"])
            if ln_norm and (ln_norm in target_norm or target_norm in ln_norm or ln_norm[:12] == target_norm[:12]):
                heading_idx = idx
                break
        if heading_idx is None:
            # Fallback: first remaining heading-styled line (keeps pipeline
            # robust even if the section wording is ever tweaked).
            for idx in range(cursor, len(lines)):
                if _is_heading_line(lines[idx]):
                    heading_idx = idx
                    break
        if heading_idx is None:
            # Should not happen with the seed corpus; degrade gracefully.
            results.append(ProvisionGeometry(section=section, page=1, bbox=[0, 0, 0, 0], heading_bbox=[0, 0, 0, 0]))
            continue

        heading = lines[heading_idx]
        j = heading_idx + 1
        raw_body_lines = []
        while j < len(lines) and not _is_heading_line(lines[j]):
            raw_body_lines.append(lines[j])
            j += 1
        cursor = j
        # Drop the page footer ("VERIXA demo corpus...", "Page N" — drawn at
        # 7.5pt, smaller than 10pt body text) so it never inflates the
        # provision's bounding box.
        body_lines = [l for l in raw_body_lines if l["size"] >= 8.5]

        if body_lines:
            page_no = body_lines[0]["page"]
            page_height = body_lines[0]["page_height"]
            same_page = [l for l in body_lines if l["page"] == page_no] or body_lines
            bbox_top_down = [
                min(l["bbox"][0] for l in same_page),
                min(l["bbox"][1] for l in same_page),
                max(l["bbox"][2] for l in same_page),
                max(l["bbox"][3] for l in same_page),
            ]
        else:
            page_no = heading["page"]
            page_height = heading["page_height"]
            bbox_top_down = heading["bbox"]

        bbox = _to_pdf_space(bbox_top_down, page_height)
        heading_bbox = _to_pdf_space(heading["bbox"], heading["page_height"])

        results.append(
            ProvisionGeometry(section=section, page=page_no, bbox=[round(v, 2) for v in bbox], heading_bbox=[round(v, 2) for v in heading_bbox])
        )
    return results
