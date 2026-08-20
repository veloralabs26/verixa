from fastapi import APIRouter, HTTPException, Query

from app import db
from app.assessment_engine import (
    DIM_INDEX,
    DIM_IDS,
    NODE_INDEX,
    NODE_IDS,
    compute_cell,
    compute_gaps,
    apply_blocking_override,
    compute_matrix,
    doc_type_lookup,
)
from app.models import Citation, Claim, EvaluateFindingResponse, EvaluateNoEvidenceResponse, Finding
from app.scenarios import get_scenarios
from app.seed.assessment import FINETUNE_RATIONALE, FINETUNED_WEIGHTS, FOUNDATION_WEIGHTS, SYSTEM_PROFILE
from app.seed.corpus import DIMENSIONS
from app.state import retrieval_service

router = APIRouter(tags=["assessments"])

ASSESSMENT_ID = "main"
SUFFICIENCY_THRESHOLD = 0.02


def _require_assessment(assessment_id: str):
    if assessment_id != ASSESSMENT_ID:
        raise HTTPException(404, "assessment not found")


@router.get("/api/workspaces/{workspace_id}/assessments/{assessment_id}")
async def get_assessment(workspace_id: str, assessment_id: str, mode: str = Query("finetuned", pattern="^(foundation|finetuned)$")):
    _require_assessment(assessment_id)
    matrix = compute_matrix(workspace_id, retrieval_service, mode=mode)
    # A blocking gap blocks — see apply_blocking_override().
    gaps = compute_gaps(matrix, doc_type_lookup())
    matrix = apply_blocking_override(matrix, gaps)
    await db.audit_event(workspace_id, "assessment.viewed", "user", {"assessment_id": assessment_id, "mode": mode})
    return {"assessment_id": assessment_id, "system_id": SYSTEM_PROFILE["id"], **matrix}


@router.post(
    "/api/workspaces/{workspace_id}/assessments/{assessment_id}/dimensions/{dimension_id}/nodes/{node_id}/evaluate",
    response_model=EvaluateFindingResponse | EvaluateNoEvidenceResponse,
)
async def evaluate_cell(workspace_id: str, assessment_id: str, dimension_id: str, node_id: str):
    _require_assessment(assessment_id)
    if dimension_id not in DIM_INDEX:
        raise HTTPException(404, "unknown dimension")
    if node_id not in NODE_INDEX:
        raise HTTPException(404, "unknown node")

    dim_name = DIM_INDEX[dimension_id]["name"]
    node_name = NODE_INDEX[node_id]["name"]

    cell = compute_cell(workspace_id, dimension_id, node_id, retrieval_service, SYSTEM_PROFILE["facts"])

    query_text = f"{dim_name} {node_name}"
    top_score = retrieval_service.top_score_for_query(workspace_id, query_text)
    nearest = retrieval_service.search_hybrid(workspace_id, query_text, top_k=3)
    nearest_citations = [
        Citation(
            chunk_id=h.payload.get("chunk_id"),
            document_id=h.payload.get("document_id"),
            document_title=h.payload.get("document_title"),
            authority=h.payload.get("authority"),
            section=h.payload.get("section"),
            page=h.payload.get("page"),
            bbox=h.payload.get("bbox"),
            quoted_text=h.payload.get("quoted_text"),
            language=h.payload.get("language"),
            score=round(h.rerank_score, 4),
        )
        for h in nearest
    ]

    insufficient = top_score < SUFFICIENCY_THRESHOLD

    if cell["status"] == "unknown":
        await db.audit_event(workspace_id, "evaluate.no_evidence", "user", {"dimension": dimension_id, "node": node_id, "reason": "standards_gap"})
        return EvaluateNoEvidenceResponse(
            reason=f"No corpus provision addresses the dimension '{dim_name}' anywhere in the knowledge base. "
            f"This is a standards/knowledge-base gap, not a fact about the system under assessment.",
            nearest_evidence=nearest_citations,
            corpus_gap_suggestion=f"Ingest a standard, regulation, or guideline explicitly covering '{dim_name}' "
            f"before this dimension can be assessed.",
            dimension=dimension_id,
            node=node_id,
        )

    if cell["status"] == "na" or insufficient:
        reason = (
            f"The corpus addresses '{dim_name}' elsewhere, but no provision links it to the '{node_name}' node."
            if cell["status"] == "na"
            else f"Retrieved evidence for '{dim_name}' × '{node_name}' falls below the sufficiency threshold "
            f"(top score {top_score:.4f} < {SUFFICIENCY_THRESHOLD}) for a defensible finding."
        )
        await db.audit_event(workspace_id, "evaluate.no_evidence", "user", {"dimension": dimension_id, "node": node_id, "reason": "na_or_insufficient"})
        return EvaluateNoEvidenceResponse(
            reason=reason,
            nearest_evidence=nearest_citations,
            corpus_gap_suggestion=f"Ingest a provision that specifically maps '{dim_name}' to the '{node_name}' pipeline node.",
            dimension=dimension_id,
            node=node_id,
        )

    claims = []
    for rationale, citation_payload in zip(cell["rationales"], cell["citations"]):
        claims.append(
            Claim(
                text=rationale["rationale"],
                citations=[Citation(**citation_payload)],
            )
        )

    await db.audit_event(workspace_id, "evaluate.finding", "user", {"dimension": dimension_id, "node": node_id, "status": cell["status"]})
    return EvaluateFindingResponse(
        finding=Finding(claims=claims),
        confidence=cell["confidence"],
        cell_status=cell["status"],
        dimension=dimension_id,
        node=node_id,
    )


@router.get("/api/workspaces/{workspace_id}/assessments/{assessment_id}/gaps")
async def get_gaps(workspace_id: str, assessment_id: str, mode: str = Query("finetuned", pattern="^(foundation|finetuned)$")):
    _require_assessment(assessment_id)
    matrix = compute_matrix(workspace_id, retrieval_service, mode=mode)
    gaps = compute_gaps(matrix, doc_type_lookup())
    await db.audit_event(workspace_id, "gaps.viewed", "user", {"assessment_id": assessment_id, "total": gaps["total"]})
    return {"assessment_id": assessment_id, **gaps}


@router.get("/api/workspaces/{workspace_id}/assessments/{assessment_id}/scenarios")
async def get_scenarios_endpoint(workspace_id: str, assessment_id: str):
    _require_assessment(assessment_id)
    scenarios = get_scenarios(workspace_id, retrieval_service)
    await db.audit_event(workspace_id, "scenarios.viewed", "user", {"assessment_id": assessment_id, "count": len(scenarios)})
    return {"assessment_id": assessment_id, "scenarios": scenarios}


@router.get("/api/workspaces/{workspace_id}/assessments/{assessment_id}/weights")
async def get_weights(workspace_id: str, assessment_id: str, mode: str = Query("foundation", pattern="^(foundation|finetuned)$")):
    _require_assessment(assessment_id)
    table = FINETUNED_WEIGHTS if mode == "finetuned" else FOUNDATION_WEIGHTS
    rows = []
    for dim_id, dim_name, dim_name_ar, factors in DIMENSIONS:
        weight = table.get(dim_id, 1.0)
        rows.append(
            {
                "dimension": dim_id,
                "name": dim_name,
                "name_ar": dim_name_ar,
                "weight": weight,
                "rationale": FINETUNE_RATIONALE.get(dim_id) if mode == "finetuned" else "Foundation default: all dimensions weighted equally (1.0).",
            }
        )
    return {"assessment_id": assessment_id, "mode": mode, "weights": rows}
