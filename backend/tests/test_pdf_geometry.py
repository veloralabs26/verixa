"""
Regression test for the citation bbox coordinate contract.

The Citation model (app/models.py) and the frontend's bboxToCanvasRect both
document the same contract: bbox = [x0, y0, x1, y1] in PDF-native space —
origin bottom-left, y increasing upward. pdfplumber itself reports the
opposite convention (top-left origin, y increasing downward via `top`/
`bottom`). A prior version of app/pdf_geometry.py passed pdfplumber's raw
top-down coordinates straight through, which silently violated the contract:
every extracted bbox was vertically mirrored, so the frontend's highlight
overlay rendered over the wrong region of the page (verified by hand — a
citation for the *first* provision on a page rendered its highlight box near
the *bottom* of the page, and vice versa).

This test pins the fix: a provision known (by independent pdfplumber
inspection) to sit near the top of the page must yield a HIGH y in the
returned bbox (close to page height), and a provision near the bottom of the
page must yield a LOW y — the bottom-left-origin behavior — not the reverse.
"""
import os

from app.config import PDFS_DIR
from app.pdf_geometry import extract_provision_geometry
from app.seed.corpus import DOCUMENTS


def _doc(doc_id: str):
    return next(d for d in DOCUMENTS if d["id"] == doc_id)


def test_bbox_is_pdf_native_bottom_left_origin():
    doc = _doc("sfda-mds-g010")
    pdf_path = os.path.join(PDFS_DIR, "sfda-mds-g010.pdf")
    geoms = extract_provision_geometry(pdf_path, doc["provisions"])

    by_section = {g.section: g for g in geoms}
    first = by_section["§6.2 Change notification"]  # first provision on the page
    last = by_section["§9 Post-market surveillance"]  # last provision on the page

    assert first.page == last.page == 1

    # Both provisions must report positive, in-page coordinates.
    for g in (first, last):
        for v in g.bbox:
            assert v >= 0

    # PDF-native, y-up: a box nearer the TOP of the page has a LARGER y than
    # a box nearer the BOTTOM of the page. The first provision on the page
    # (visually near the top) must therefore have a higher y1 than the last
    # provision on the page (visually near the bottom).
    assert first.bbox[3] > last.bbox[3], (
        f"bbox y-origin looks flipped: first-on-page bbox={first.bbox}, "
        f"last-on-page bbox={last.bbox} — expected first-on-page to have the "
        f"larger y (PDF bottom-left origin), got the opposite."
    )

    # Sanity: the first provision's box should sit in the upper half of the
    # page (y closer to page height than to 0); pages are ~841.89pt tall.
    assert first.bbox[3] > 420
    # And the last provision's box should sit in the lower half.
    assert last.bbox[3] < 420
