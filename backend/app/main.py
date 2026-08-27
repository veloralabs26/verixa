"""VERIXA FastAPI application entrypoint."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRoute

from app import db
from app.config import DEFAULT_WORKSPACE
from app.ingest import run_ingestion
from app.routers import assessments, audit, corpus, meta, systems
from app.state import retrieval_service


def _generate_unique_id(route: APIRoute) -> str:
    tag = route.tags[0] if route.tags else "default"
    return f"{tag}-{route.name}"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.init_db()
    # The dense embedder (TF-IDF+SVD) and BM25 vocabulary are fit in-process
    # and are not persisted, so ingestion always (re)runs here at process
    # startup — this is what makes every endpoint serve real, freshly
    # computed data rather than a stale snapshot. `run.sh` calls this same
    # startup path; there is no separate offline ingestion process to drift
    # out of sync with the running server.
    await run_ingestion(DEFAULT_WORKSPACE, retrieval_service, recreate=True)
    yield
    await db.close_db()


app = FastAPI(
    title="VERIXA AI Readiness Assessment API",
    version="1.0.0",
    generate_unique_id_function=_generate_unique_id,
    lifespan=lifespan,
)

cors_origins = os.environ.get("VERIXA_CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

health_router = APIRouter(tags=["health"])


@health_router.get("/health")
async def health():
    return {"status": "ok", "service": "verixa-backend"}


app.include_router(health_router)
app.include_router(meta.router)
app.include_router(corpus.router)
app.include_router(systems.router)
app.include_router(assessments.router)
app.include_router(audit.router)
