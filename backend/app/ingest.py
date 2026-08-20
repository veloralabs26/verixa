"""
Ingestion pipeline: parse -> chunk -> contextualize -> embed -> index.

Every stage is real and logged to SQLite via app.db.set_ingest_stage so
`GET /corpus/documents/{id}` can show genuine ingest status, not a canned
"done" flag.

Stage notes:
  parse          pdfplumber extracts real page numbers + bounding boxes per
                 provision (app.pdf_geometry).
  chunk          one chunk per provision (the corpus's natural unit).
  contextualize  prepends a short, template-generated one-line context
                 ("This excerpt is from <title> (<authority>), section
                 <section>.") before embedding — a cheap offline stand-in for
                 an LLM-generated contextual prefix (Anthropic's "contextual
                 retrieval" technique). HONESTY NOTE: production swap is a
                 Claude Haiku call that reads the whole document and writes a
                 genuinely situating sentence; this template version only
                 knows the document title and section heading.
  embed          TfidfLsaEmbedder (see app/embedding.py).
  index          RetrievalService upserts dense + sparse vectors into Qdrant.
"""
from __future__ import annotations

import os
import uuid
from typing import Any

from app import db
from app.config import PDFS_DIR
from app.pdf_geometry import extract_provision_geometry
from app.retrieval import RetrievalService
from app.seed.corpus import DOCUMENTS

# Deterministic, collision-free enough for a 34-chunk demo corpus.
_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_DNS, "verixa.chunks")


def _point_id(workspace_id: str, document_id: str, order: int) -> str:
    return str(uuid.uuid5(_NAMESPACE, f"{workspace_id}:{document_id}:{order}"))


def _contextualize(document_title: str, authority: str, section: str, text: str) -> str:
    prefix = f"This excerpt is from {document_title} ({authority}), section \"{section}\". "
    return prefix + text


async def run_ingestion(workspace_id: str, retrieval: RetrievalService, recreate: bool = True) -> dict[str, Any]:
    await db.audit_event(workspace_id, "ingestion.started", "system", {"documents": len(DOCUMENTS)})

    all_chunks: list[dict] = []
    per_doc_provisions: dict[str, list[dict]] = {}

    for doc in DOCUMENTS:
        document_id = doc["id"]
        pdf_path = os.path.join(PDFS_DIR, f"{document_id}.pdf")

        # --- parse ------------------------------------------------------
        try:
            geoms = extract_provision_geometry(pdf_path, doc["provisions"])
            await db.set_ingest_stage(workspace_id, document_id, "parse", "ok", f"{len(geoms)} provisions geolocated")
        except Exception as exc:  # pragma: no cover - defensive
            await db.set_ingest_stage(workspace_id, document_id, "parse", "error", str(exc))
            raise

        provisions_out = []
        for order, ((section, text, dims, nodes), geom) in enumerate(zip(doc["provisions"], geoms)):
            # --- chunk ----------------------------------------------------
            chunk_id = _point_id(workspace_id, document_id, order)
            # --- contextualize ---------------------------------------------
            contextualized = _contextualize(doc["title"], doc["authority"], section, text)

            payload = {
                "workspace_id": workspace_id,
                "document_id": document_id,
                "document_title": doc["title"],
                "authority": doc["authority"],
                "doc_type": doc["doc_type"],
                "section": section,
                "page": geom.page,
                "bbox": geom.bbox,
                "char_span": [0, len(text)],
                "quoted_text": text,
                "language": doc["language"],
                "dimensions": dims,
                "nodes": nodes,
                "order": order,
                "chunk_id": chunk_id,
            }
            all_chunks.append({"id": chunk_id, "text": contextualized, "payload": payload})
            provisions_out.append(payload)

        per_doc_provisions[document_id] = provisions_out
        await db.set_ingest_stage(workspace_id, document_id, "chunk", "ok", f"{len(provisions_out)} chunks")
        await db.set_ingest_stage(workspace_id, document_id, "contextualize", "ok", "template contextualization applied")

    # --- embed + index (batched across the whole corpus so the LSA basis
    # and BM25 idf statistics are fit over the full vocabulary) ------------
    texts = [c["text"] for c in all_chunks]
    retrieval.embedder.fit(texts)
    retrieval.fit_sparse(texts)
    retrieval.ensure_collection(recreate=recreate)
    n = retrieval.upsert_chunks(all_chunks)

    for doc in DOCUMENTS:
        await db.set_ingest_stage(workspace_id, doc["id"], "embed", "ok", f"dense dim={retrieval.embedder.dim}")
        await db.set_ingest_stage(workspace_id, doc["id"], "index", "ok", "upserted to qdrant collection 'chunks'")

    await db.audit_event(workspace_id, "ingestion.completed", "system", {"chunks_indexed": n})
    return {"chunks_indexed": n, "documents": len(DOCUMENTS), "provisions_by_document": {k: len(v) for k, v in per_doc_provisions.items()}}
