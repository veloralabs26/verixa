"""
The assessment engine: turns (corpus evidence via RetrievalService) + (system
profile facts) into a computed 13x7 matrix, per-dimension rollups, an overall
band, and a derived gap register. No cell value is authored; every one is a
function of the corpus and the profile (change either and the outputs change).
"""
from __future__ import annotations

from typing import Any, Optional

from app.retrieval import RetrievalService
from app.seed.assessment import (
    CHECKS,
    FINETUNE_RATIONALE,
    FINETUNED_WEIGHTS,
    FOUNDATION_WEIGHTS,
    SYSTEM_PROFILE,
    check_index,
    evaluate_check,
)
from app.seed.corpus import DIMENSIONS, PIPELINE_NODES

DIM_INDEX = {d[0]: {"id": d[0], "name": d[1], "name_ar": d[2], "factors": d[3]} for d in DIMENSIONS}
NODE_INDEX = {n[0]: {"id": n[0], "name": n[1], "name_ar": n[2], "desc": n[3], "desc_ar": n[4]} for n in PIPELINE_NODES}
DIM_IDS = [d[0] for d in DIMENSIONS]
NODE_IDS = [n[0] for n in PIPELINE_NODES]

STATUS_VALUE = {"met": 1.0, "partial": 0.5, "unmet": 0.0}
REGULATORY_DOC_TYPES = {"Regulation", "Law"}

_CHECKS_IDX = check_index()


def _weight_for(dimension_id: str, mode: str) -> float:
    table = FINETUNED_WEIGHTS if mode == "finetuned" else FOUNDATION_WEIGHTS
    return table.get(dimension_id, 1.0)


def _citation_from_payload(payload: dict) -> dict:
    return {
        "chunk_id": payload.get("chunk_id"),
        "document_id": payload.get("document_id"),
        "document_title": payload.get("document_title"),
        "authority": payload.get("authority"),
        "section": payload.get("section"),
        "page": payload.get("page"),
        "bbox": payload.get("bbox"),
        "quoted_text": payload.get("quoted_text"),
        "language": payload.get("language"),
    }


def compute_cell(workspace_id: str, dimension_id: str, node_id: str, retrieval: RetrievalService, facts: dict) -> dict:
    has_any_dim_coverage = retrieval.dimension_has_any_coverage(workspace_id, dimension_id)
    if not has_any_dim_coverage:
        return {
            "dimension": dimension_id,
            "node": node_id,
            "status": "unknown",
            "citations": [],
            "rationales": [],
            "confidence": 0.15,
        }

    linked = retrieval.search_by_dimension_node(workspace_id, dimension_id, node_id, top_k=20)
    if not linked:
        return {
            "dimension": dimension_id,
            "node": node_id,
            "status": "na",
            "citations": [],
            "rationales": [],
            "confidence": 0.95,
        }

    citations = []
    rationales = []
    statuses = []
    for chunk in linked:
        payload = chunk.payload
        check = _CHECKS_IDX.get((payload.get("document_id"), payload.get("section")))
        if check:
            status, rationale = evaluate_check(check, facts)
        else:
            status, rationale = "unknown", "No check defined for this provision."
        statuses.append(status)
        citations.append(_citation_from_payload(payload))
        rationales.append(
            {
                "document_id": payload.get("document_id"),
                "document_title": payload.get("document_title"),
                "section": payload.get("section"),
                "status": status,
                "rationale": rationale,
            }
        )

    considered = [s for s in statuses if s in STATUS_VALUE]
    if not considered:
        agg = "unknown"
    elif all(s == "met" for s in considered):
        agg = "met"
    elif any(s == "unmet" for s in considered):
        # Worst-case-dominant aggregation: a single fully-unmet provision
        # (e.g. a hard regulatory violation) is never diluted to "partial"
        # by an unrelated, better-scoring provision linked to the same cell.
        agg = "unmet"
    else:
        agg = "partial"

    if agg == "unknown":
        confidence = 0.25
    else:
        met_frac = considered.count("met") / len(considered)
        confidence = round(0.55 + 0.35 * met_frac + 0.05 * min(len(considered), 3), 3)
        confidence = min(confidence, 0.98)

    return {
        "dimension": dimension_id,
        "node": node_id,
        "status": agg,
        "citations": citations,
        "rationales": rationales,
        "confidence": confidence,
    }


def compute_matrix(workspace_id: str, retrieval: RetrievalService, mode: str = "finetuned", facts: Optional[dict] = None) -> dict:
    facts = facts if facts is not None else SYSTEM_PROFILE["facts"]
    rows = []
    all_cells = []
    for dim_id in DIM_IDS:
        cells = {}
        for node_id in NODE_IDS:
            cell = compute_cell(workspace_id, dim_id, node_id, retrieval, facts)
            cells[node_id] = cell
            all_cells.append(cell)

        applicable = [c for c in cells.values() if c["status"] in STATUS_VALUE]
        evaluated_or_gap = [c for c in cells.values() if c["status"] in ("met", "partial", "unmet")]
        coverage_pct = round(100.0 * len(evaluated_or_gap) / len(NODE_IDS), 1)
        row_score = round(sum(STATUS_VALUE[c["status"]] for c in applicable) / len(applicable), 3) if applicable else 0.0
        weight = _weight_for(dim_id, mode)

        rows.append(
            {
                "dimension": DIM_INDEX[dim_id],
                "cells": cells,
                "coverage_pct": coverage_pct,
                "weight": weight,
                "row_score": row_score,
                "weighted_score": round(row_score * weight, 3),
            }
        )

    total_weight = sum(r["weight"] for r in rows) or 1.0
    overall_score = round(sum(r["row_score"] * r["weight"] for r in rows) / total_weight, 3)

    # Band from score, then a hard override: a blocking gap blocks.
    #
    # Without the override the engine can report "conditional" while nine
    # blocking findings are open, because a high score on well-covered
    # dimensions averages away a small number of severe failures. For a
    # readiness verdict that is the wrong behaviour — a single unmet
    # regulatory mandate on a heavily-weighted dimension is disqualifying
    # regardless of how the rest of the matrix scores. The numeric score is
    # still reported unchanged so the override is visible, not hidden.
    if overall_score >= 0.85:
        band = "ready"
    elif overall_score >= 0.65:
        band = "ready_with_controls"
    elif overall_score >= 0.40:
        band = "conditional"
    else:
        band = "not_ready"

    # The override itself is applied by `apply_blocking_override()` once gaps
    # have been derived, so blocking-severity logic lives in exactly one place
    # (`_severity`) rather than being reimplemented here.

    status_counts: dict[str, int] = {}
    for c in all_cells:
        status_counts[c["status"]] = status_counts.get(c["status"], 0) + 1

    return {
        "workspace_id": workspace_id,
        "mode": mode,
        "rows": rows,
        "nodes": [NODE_INDEX[n] for n in NODE_IDS],
        "overall_score": overall_score,
        "band": band,
        "formula": "overall_score = Σ(weight_d × row_score_d) / Σ(weight_d), "
        "row_score_d = mean(cell_value) over cells with status in {met=1.0, partial=0.5, unmet=0.0}; "
        "na/unknown cells are excluded from row_score but counted in coverage_pct.",
        "status_distribution": status_counts,
    }


def _gap_type_for(status: str, rationale_entries: list[dict]) -> str:
    if status == "unknown":
        return "standards"
    doc_types = set()
    for r in rationale_entries:
        doc_types.add(r.get("_doc_type"))
    if doc_types & REGULATORY_DOC_TYPES:
        return "policy"
    return "implementation"


def _severity(weight: float, status: str, has_regulatory_unmet: bool, regulatory_citation: Optional[dict]) -> tuple[str, str]:
    if status == "unmet" and weight >= 0.8 and has_regulatory_unmet and regulatory_citation:
        explanation = (
            f"Blocking — dimension weight {weight:.2f} × unmet × regulatory mandate "
            f"({regulatory_citation['authority']} {regulatory_citation['document_id']} {regulatory_citation['section']})"
        )
        return "blocking", explanation
    if weight >= 0.8:
        level = "high"
    elif weight >= 0.5:
        level = "medium"
    else:
        level = "low"
    basis = "no corpus coverage" if status == "unknown" else "unmet requirement"
    explanation = f"{level.title()} — dimension weight {weight:.2f} × {basis}"
    return level, explanation


def _remediation(gap_type: str, dim_name: str, node_name: str) -> str:
    if gap_type == "standards":
        return (
            f"No corpus provision addresses '{dim_name}' at all. Commission or ingest a standard/policy "
            f"covering this dimension before it can be assessed — this is a knowledge-base gap, not a "
            f"system defect."
        )
    if gap_type == "policy":
        return f"Bring the '{node_name}' node into compliance with the cited regulatory provision(s) for '{dim_name}' before deployment."
    return f"Implement the missing operational capability at the '{node_name}' node required for '{dim_name}'."


def apply_blocking_override(matrix: dict, gaps: dict) -> dict:
    """A blocking gap blocks. Mutates and returns `matrix`.

    Without this, the engine can report 'conditional' while blocking findings
    are open: a strong score across well-covered dimensions averages away a
    small number of severe failures. For a readiness verdict that is wrong — an
    unmet regulatory mandate on a heavily-weighted dimension is disqualifying
    however well the rest of the matrix scores.

    The numeric score is deliberately left untouched, and the reason is
    returned in `band_override_reason`, so the override is visible in the UI
    and in exports rather than silently changing the verdict.
    """
    blocking = gaps.get("by_severity_counts", {}).get("blocking", 0)
    matrix["blocking_gap_count"] = blocking
    matrix["band_override_reason"] = None
    if blocking > 0 and matrix["band"] != "not_ready":
        scored_band = matrix["band"]
        matrix["band_override_reason"] = (
            f"Score {matrix['overall_score']:.3f} alone bands as '{scored_band}', but "
            f"{blocking} blocking gap(s) are open. A blocking gap is an unmet regulatory "
            f"mandate on a dimension weighted at or above 0.8; readiness cannot be asserted "
            f"while one is outstanding."
        )
        matrix["band_before_override"] = scored_band
        matrix["band"] = "not_ready"
    return matrix


def compute_gaps(matrix: dict, doc_type_by_key: dict[tuple, str]) -> dict:
    """`doc_type_by_key`: {(document_id, section): doc_type} used to derive gap_type/severity honestly
    from the failing provision's authority/doc_type, per the corpus."""
    findings = []
    for row in matrix["rows"]:
        dim = row["dimension"]
        weight = row["weight"]
        for node_id, cell in row["cells"].items():
            if cell["status"] not in ("unmet", "unknown"):
                continue
            node = NODE_INDEX[node_id]
            rationale_entries = []
            has_regulatory_unmet = False
            regulatory_citation = None
            citations_by_key = {(c["document_id"], c["section"]): c for c in cell["citations"]}
            for r in cell["rationales"]:
                doc_type = doc_type_by_key.get((r["document_id"], r["section"]), "")
                r2 = dict(r)
                r2["_doc_type"] = doc_type
                rationale_entries.append(r2)
                if r["status"] == "unmet" and doc_type in REGULATORY_DOC_TYPES:
                    has_regulatory_unmet = True
                    if regulatory_citation is None:
                        regulatory_citation = citations_by_key.get((r["document_id"], r["section"]))

            gap_type = _gap_type_for(cell["status"], rationale_entries)
            severity, severity_explanation = _severity(weight, cell["status"], has_regulatory_unmet, regulatory_citation)

            findings.append(
                {
                    "id": f"gap-{dim['id']}-{node_id}",
                    "gap_type": gap_type,
                    "severity": severity,
                    "severity_explanation": severity_explanation,
                    "dimension": dim,
                    "node": node,
                    "status": cell["status"],
                    "confidence": cell["confidence"],
                    "citations": cell["citations"],
                    "rationales": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rationale_entries],
                    "remediation": _remediation(gap_type, dim["name"], node["name"]),
                    "weight": weight,
                }
            )

    severity_order = {"blocking": 0, "high": 1, "medium": 2, "low": 3}
    findings.sort(key=lambda f: severity_order.get(f["severity"], 9))

    grouped: dict[str, list[dict]] = {"standards": [], "policy": [], "implementation": []}
    for f in findings:
        grouped[f["gap_type"]].append(f)

    return {
        "total": len(findings),
        "by_type_counts": {k: len(v) for k, v in grouped.items()},
        "by_severity_counts": {
            sev: len([f for f in findings if f["severity"] == sev]) for sev in ("blocking", "high", "medium", "low")
        },
        "grouped": grouped,
        "findings": findings,
    }


def doc_type_lookup() -> dict[tuple, str]:
    from app.seed.corpus import DOCUMENTS

    out = {}
    for doc in DOCUMENTS:
        for section, *_ in doc["provisions"]:
            out[(doc["id"], section)] = doc["doc_type"]
    return out
