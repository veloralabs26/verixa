from fastapi import APIRouter, HTTPException

from app.assessment_engine import DIM_IDS, NODE_INDEX, NODE_IDS, STATUS_VALUE, compute_matrix
from app.seed.assessment import SYSTEM_PROFILE
from app.seed.corpus import DOCUMENTS
from app.state import retrieval_service

router = APIRouter(tags=["systems"])


@router.get("/api/workspaces/{workspace_id}/systems/{system_id}")
async def get_system(workspace_id: str, system_id: str):
    if system_id != SYSTEM_PROFILE["id"]:
        raise HTTPException(404, "system not found")
    return {"workspace_id": workspace_id, **SYSTEM_PROFILE}


@router.get("/api/workspaces/{workspace_id}/systems/{system_id}/pipeline")
async def get_pipeline(workspace_id: str, system_id: str):
    if system_id != SYSTEM_PROFILE["id"]:
        raise HTTPException(404, "system not found")

    matrix = compute_matrix(workspace_id, retrieval_service, mode="finetuned")

    nodes_out = []
    for node_id in NODE_IDS:
        mapped_docs = sorted(
            {
                doc["id"]
                for doc in DOCUMENTS
                for _, _, _dims, nodes in doc["provisions"]
                if node_id in nodes
            }
        )
        col_cells = [row["cells"][node_id] for row in matrix["rows"]]
        applicable = [c for c in col_cells if c["status"] in STATUS_VALUE]
        node_score = round(sum(STATUS_VALUE[c["status"]] for c in applicable) / len(applicable), 3) if applicable else None
        status_counts = {}
        for c in col_cells:
            status_counts[c["status"]] = status_counts.get(c["status"], 0) + 1
        nodes_out.append(
            {
                **NODE_INDEX[node_id],
                "mapped_documents": mapped_docs,
                "node_score": node_score,
                "status_counts": status_counts,
            }
        )

    return {"workspace_id": workspace_id, "system_id": system_id, "nodes": nodes_out}
