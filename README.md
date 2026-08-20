# VERIXA — AI Readiness, Evidenced

VERIXA assesses whether an AI system is actually ready for deployment against
the **ITU AI Readiness 2.0** framework (13 dimensions) crossed with the
**ITU-T Y.3172** ML pipeline (7 nodes) — a 13×7 matrix where every cell is
computed from a real, citable knowledge base rather than typed in by hand.
Built for the ITU AI Readiness Hackathon (Kingdom of Saudi Arabia, 2026).

Demo use case in this repo: a wearable seizure-forecasting system, assessed
against real SFDA, SDAIA, NDMO, WHO, ITU, FDA/Health Canada/MHRA documents.

![Overview](docs/screenshots/en_overview.png)

## What makes this different

- **Computed, not authored.** Every matrix cell is derived at request time
  from (a) whether the corpus has a provision tagged to that
  dimension × pipeline-node combination, and (b) evaluating the system's
  declared facts against that provision's requirement. Change the corpus or
  the system profile and the matrix recomputes.
- **A fifth cell state: abstention.** Most of a dimension having no evidence
  in the corpus is a *knowledge-base gap*, not a "not met" finding — VERIXA
  renders it as a distinct dashed-grey state rather than forcing a guess.
  See `app/assessment_engine.py` and the Cross-domain Correlation Analysis
  row in the matrix.
- **Every claim resolves to a citation.** Page number, real bounding box
  (via pdfplumber), quoted text, retrieval score. Click a citation and land
  on the exact highlighted passage — see `app/pdf_geometry.py` and
  `src/lib/pdfCoords.ts`.
- **A blocking-gap override on the readiness verdict.** A high weighted
  score cannot outvote an open blocking regulatory gap — see
  `apply_blocking_override()` in `app/assessment_engine.py`.
- **Bilingual, first-class.** Arabic is a full RTL layout, not a translated
  skin — logical CSS only, enforced by a custom ESLint rule
  (`eslint-rules/no-physical-direction-classes.mjs`).
- **Multi-tenant isolation enforced twice**, at the query layer
  (`RetrievalService` is the only code path allowed to touch the vector
  store) and adversarially tested (`tests/test_tenant_isolation.py` plants
  a foreign tenant's vector as the closest match and asserts it is never
  returned).

![Matrix](docs/screenshots/en_matrix.png)
![Citation grounding](docs/screenshots/en_document_highlight.png)
![Arabic / RTL](docs/screenshots/ar_overview.png)

## Repository layout

```
backend/    FastAPI service — retrieval, scoring, gap register, scenarios
frontend/   Next.js 16 / React 19 app — matrix, pipeline canvas, corpus,
            document reader with citation highlighting, gap register,
            scenarios, AR/EN with RTL
seed/       Demo knowledge base: 11 real-authority documents (paraphrased
            excerpts, clearly labelled — see "Honesty" below), the system
            profile under assessment, and the rule set that scores it
docs/       Screenshots referenced in this README
```

## Running it locally

**Backend** (Python 3.11+):
```bash
cd backend
bash run.sh   # creates a venv, installs deps, ingests the corpus, serves :8000
```
Ingestion (parse → chunk → contextualize → embed → index) runs fresh on
every startup — see the docstring in `app/ingest.py` for why.

**Frontend** (Node 20+):
```bash
cd frontend
npm install
npm run dev   # serves :3000, proxies /api to the backend
```

Then open `http://localhost:3000/en/overview` (or `/ar/overview` for
Arabic).

## Honesty about the demo corpus and offline stack

This is a sandboxed hackathon demo with no network access to model hubs, so
two things are deliberately substituted for their production equivalent —
each is docstringed at the point of substitution, not hidden:

- **Retrieval:** a TF-IDF + TruncatedSVD embedder and a lexical/dimension
  reranker stand in for BGE-M3 / Cohere embed-v4 and BGE-Reranker-v2-m3.
  Real BM25 sparse vectors and real Reciprocal Rank Fusion are used as-is.
  Swapping the embedder class is the only change needed for production.
- **Corpus PDFs:** document *identities* (authority, title, publisher, year,
  URL) are real and publicly published. Provision *text* is a paraphrased
  compilation, not a verbatim quotation — every generated PDF carries a
  visible "DEMO CORPUS NOTICE" saying so. Dropping the real source PDF into
  the same ingestion pipeline requires no code change.

A citation-grounding product that quietly faked its own citations would
contradict its own thesis, so nothing here pretends otherwise.

## Tests

```bash
cd backend && source .venv/bin/activate && pytest tests/ -v
```
13 tests, including adversarial tenant-isolation checks, an abstention
regression test, and a regression test pinning the PDF bounding-box
coordinate contract (origin bottom-left, y-up — see `test_pdf_geometry.py`
for the bug this caught).

## License

MIT — see [LICENSE](LICENSE).
