import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app import db
from app.config import PDFS_DIR
from app.seed.corpus import DIMENSIONS, DOCUMENTS
from app.state import DOCUMENTS_BY_ID, retrieval_service

router = APIRouter(tags=["corpus"])

DIM_IDS = [d[0] for d in DIMENSIONS]


@router.get("/api/workspaces/{workspace_id}/corpus/documents")
async def list_documents(workspace_id: str):
    out = []
    for doc in DOCUMENTS:
        dims_touched = sorted({dim for _, _, dims, _ in doc["provisions"] for dim in dims})
        out.append(
            {
                "id": doc["id"],
                "authority": doc["authority"],
                "title": doc["title"],
                "title_ar": doc["title_ar"],
                "publisher": doc["publisher"],
                "year": doc["year"],
                "language": doc["language"],
                "doc_type": doc["doc_type"],
                "provision_count": len(doc["provisions"]),
                "dimension_pips": dims_touched,
            }
        )
    return {"workspace_id": workspace_id, "documents": out}


@router.get("/api/workspaces/{workspace_id}/corpus/documents/{document_id}")
async def get_document(workspace_id: str, document_id: str):
    doc = DOCUMENTS_BY_ID.get(document_id)
    if not doc:
        raise HTTPException(404, "document not found")
    provisions = []
    for section, text, dims, nodes in doc["provisions"]:
        provisions.append({"section": section, "text": text, "dimensions": dims, "nodes": nodes})
    ingest_status = await db.get_ingest_status(workspace_id, document_id)
    return {
        "id": doc["id"],
        "authority": doc["authority"],
        "title": doc["title"],
        "title_ar": doc["title_ar"],
        "publisher": doc["publisher"],
        "year": doc["year"],
        "language": doc["language"],
        "doc_type": doc["doc_type"],
        "url": doc["url"],
        "provisions": provisions,
        "ingest_status": ingest_status,
    }


@router.get("/api/workspaces/{workspace_id}/corpus/documents/{document_id}/file")
async def get_document_file(workspace_id: str, document_id: str):
    if document_id not in DOCUMENTS_BY_ID:
        raise HTTPException(404, "document not found")
    path = os.path.join(PDFS_DIR, f"{document_id}.pdf")
    if not os.path.exists(path):
        raise HTTPException(404, "pdf not found")
    return FileResponse(path, media_type="application/pdf", filename=f"{document_id}.pdf")


@router.get("/api/workspaces/{workspace_id}/corpus/coverage")
async def corpus_coverage(workspace_id: str):
    counts = {d: 0 for d in DIM_IDS}
    for doc in DOCUMENTS:
        for _, _, dims, _ in doc["provisions"]:
            for d in dims:
                counts[d] = counts.get(d, 0) + 1

    dim_meta = {d[0]: {"name": d[1], "name_ar": d[2]} for d in DIMENSIONS}
    rows = []
    for d in DIM_IDS:
        n = counts.get(d, 0)
        status = "covered" if n >= 2 else ("partial" if n == 1 else "gap")
        rows.append({"dimension": d, "name": dim_meta[d]["name"], "name_ar": dim_meta[d]["name_ar"], "provision_count": n, "status": status})

    summary = {
        "covered": len([r for r in rows if r["status"] == "covered"]),
        "partial": len([r for r in rows if r["status"] == "partial"]),
        "gap": len([r for r in rows if r["status"] == "gap"]),
    }
    return {"workspace_id": workspace_id, "rows": rows, "summary": summary}


class SearchRequest(BaseModel):
    query: str
    dimension: str | None = None
    node: str | None = None
    top_k: int = 8


@router.post("/api/workspaces/{workspace_id}/corpus/search")
async def search_corpus(workspace_id: str, req: SearchRequest):
    hits = retrieval_service.search_hybrid(
        workspace_id, req.query, top_k=req.top_k, dimension=req.dimension, node=req.node
    )
    await db.audit_event(
        workspace_id, "corpus.search", "user",
        {"query": req.query, "dimension": req.dimension, "node": req.node, "results": len(hits)},
    )
    return {
        "workspace_id": workspace_id,
        "query": req.query,
        "results": [
            {
                "chunk_id": h.chunk_id,
                "score": round(h.score, 4),
                "rerank_score": round(h.rerank_score, 4),
                "document_id": h.payload.get("document_id"),
                "document_title": h.payload.get("document_title"),
                "authority": h.payload.get("authority"),
                "section": h.payload.get("section"),
                "page": h.payload.get("page"),
                "bbox": h.payload.get("bbox"),
                "quoted_text": h.payload.get("quoted_text"),
                "language": h.payload.get("language"),
                "dimensions": h.payload.get("dimensions"),
                "nodes": h.payload.get("nodes"),
            }
            for h in hits
        ],
    }
