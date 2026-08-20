# VERIXA backend

An AI Readiness Assessment API for a demonstration health-AI system, running
entirely offline against a small seeded regulatory/standards corpus.

## Run it

```bash
bash run.sh
```

This creates `.venv`, installs `requirements.txt`, and starts uvicorn on
`:8000`. Ingestion (parse → chunk → contextualize → embed → index) runs
automatically as part of FastAPI's startup lifespan — see "why ingestion
isn't a separate CLI step" below.

```bash
curl localhost:8000/health
curl localhost:8000/api/workspaces/ksa-health/assessments/main
```

## Run the tests

```bash
source .venv/bin/activate
pytest tests/ -q
```

---

## What is REAL

- **PDF parsing and bounding boxes.** `app/pdf_geometry.py` uses `pdfplumber`
  to parse the actual seed PDFs word-by-word, groups words into lines by
  vertical position, and locates each provision's heading (bold, ~10.5pt)
  and body lines (everything until the next heading, with the 7.5pt page
  footer explicitly filtered out). The page number and bounding box on every
  citation come straight out of the parsed PDF content stream — nothing is
  synthesised or hand-entered.
- **The retrieval pipeline.** Hybrid search genuinely runs two legs and
  fuses them:
  - Dense leg: `TfidfLsaEmbedder` (TF-IDF → TruncatedSVD) fit on the corpus,
    producing real dense vectors from real corpus statistics.
  - Sparse leg: real BM25 (Okapi) term weights, computed from
    `rank_bm25.BM25Okapi`'s own idf/tf/avgdl statistics and stored as a
    genuine Qdrant sparse vector.
  - Fusion: Qdrant's server-side Reciprocal Rank Fusion (`Fusion.RRF`) over
    both legs, both scoped by a mandatory `workspace_id` filter.
  - Rerank: a lexical-overlap + dimension/node-match scorer on top of the
    fused results (see honesty note below).
- **Tenant isolation.** `RetrievalService` is the only module in the backend
  that imports `qdrant_client`, and every one of its query methods applies a
  `workspace_id` filter inside the Qdrant query itself. `tests/test_tenant_isolation.py`
  plants a foreign-workspace point using the *exact* query embedding (the
  worst-case adversarial nearest-neighbour) and proves it is still excluded.
- **The assessment matrix.** Every one of the 13×7 = 91 cells in
  `app/assessment_engine.py` is computed from (a) which corpus provisions are
  tagged with that dimension and that Y.3172 node, fetched live through
  `RetrievalService`, and (b) `evaluate_check()` run against
  `SYSTEM_PROFILE["facts"]`. Change the corpus or the profile and the matrix,
  gaps, weights, and band all change — nothing is hardcoded.
- **Gap generation.** `compute_gaps()` derives every finding directly from
  `unmet`/`unknown` cells: `gap_type` from the failing provision's
  `doc_type` (Regulation/Law → `policy`, everything else → `implementation`,
  zero corpus coverage → `standards`), and `severity`/`severity_explanation`
  from `weight × status × doc_type`, e.g. *"Blocking — dimension weight 0.95
  × unmet × regulatory mandate (SFDA sfda-mds-g010 §8 Labelling and claims)"*.
- **Abstention.** `POST .../evaluate` genuinely gates on (1) whether any
  corpus provision tags the dimension at all, (2) whether a provision links
  the dimension to the specific node, and (3) a retrieval-score sufficiency
  threshold — returning `no_evidence` with real nearest-neighbour citations
  and a corpus-gap suggestion rather than fabricating a finding. A `Claim`
  with zero citations is rejected by a Pydantic validator, server-side,
  unconditionally.
- **Scenarios.** All four evaluation scenarios' "triggering policies" are
  produced by running each step's query through the real
  `RetrievalService.search_hybrid`, not hardcoded citation lists.
- **Audit log.** Append-only, backed by SQLite (`aiosqlite`), written on
  every search, evaluate, gap, scenario, and assessment view.

## What is a DEMO SUBSTITUTE (be aware of these two)

1. **The embedder is not a neural model.** `TfidfLsaEmbedder`
   (`app/embedding.py`) is classical TF-IDF + TruncatedSVD (LSA), fit
   directly on this small corpus, because this environment has no internet
   access to any model hub — no sentence-transformers, no BGE, no Cohere.
   It produces genuine dense vectors with real corpus-derived structure, but
   it has no learned world knowledge. **Production swap:** implement the
   same `Embedder` interface backed by BGE-M3 (open weights) or Cohere
   embed-v4 (API) — no other module changes, since `RetrievalService` only
   calls `embed_query` / `embed_documents`.
2. **The reranker is a demo scorer, not a neural cross-encoder.**
   `RetrievalService._rerank` combines the RRF-fused score with a lexical
   token-overlap ratio and a dimension/node match bonus. It is deterministic
   and fully explainable, but it is not BGE-reranker-v2-m3.
   **Production swap:** same call signature, drop in a real cross-encoder.
3. **The corpus PDFs are an excerpt compilation, not the source documents.**
   Every entry in `app/seed/corpus.py` names a real, publicly published
   document (correct authority, title, publisher, URL) but the `provisions`
   text is a paraphrased summary written for this demo, not a verbatim
   quotation — this is stated on a banner on every generated PDF page. The
   ingestion pipeline that parses them (real bounding boxes, real page
   numbers) is unchanged from what it would do with the actual regulator
   PDF; dropping the real source PDF into `app/seed/pdfs/<document_id>.pdf`
   requires no code change to get verbatim citations.
4. **Contextualization is template-based, not LLM-generated.** Each chunk is
   prefixed with `"This excerpt is from <title> (<authority>), section
   '<section>'."` before embedding — a cheap offline stand-in for
   Anthropic's contextual-retrieval technique. **Production swap:** a Claude
   Haiku call that reads the full document and writes a genuinely situating
   sentence per chunk.

## Why ingestion isn't a separate CLI step

The TF-IDF vocabulary/SVD basis and the BM25 idf statistics are fit
in-process and are not persisted anywhere — only the resulting vectors are
written to the local (on-disk) Qdrant collection. If ingestion ran as a
separate process before `uvicorn` started, the running server would have no
way to re-embed a query with the same basis the stored vectors were built
against. So ingestion runs once, synchronously, in FastAPI's `lifespan`
startup hook, every time the process starts — logged per document per stage
to SQLite (`GET /api/workspaces/{ws}/corpus/documents/{id}` shows the
per-stage `ingest_status`), and completes in well under a second for this
34-provision corpus.

## Architecture

```
app/
  config.py            paths, collection name, sufficiency threshold
  db.py                 SQLite (aiosqlite): audit log + ingest status
  embedding.py           Embedder interface + TfidfLsaEmbedder (demo dense leg)
  pdf_geometry.py        pdfplumber -> real per-provision page/bbox
  retrieval.py            RetrievalService — the ONLY module that imports qdrant_client
  ingest.py                parse -> chunk -> contextualize -> embed -> index
  assessment_engine.py     computes the 13x7 matrix, weights, band, gaps
  scenarios.py              4 scenarios, citations retrieved live
  models.py                  Pydantic schemas incl. the abstention contract
  routers/                    meta, corpus, systems, assessments, audit
  seed/                        copied verbatim from /home/claude/verixa/seed
tests/
run.sh
```

## Tenant model

A single Qdrant collection (`chunks`) holds points for every workspace,
distinguished by a `workspace_id` payload field. Only the default demo
workspace (`ksa-health`) is populated by `run_ingestion` at startup; the
`intruder-workspace` used in `tests/test_tenant_isolation.py` exists purely
to prove the filter, and is planted/queried directly through
`RetrievalService`, never through a real ingestion run.
