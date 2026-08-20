"""Process-wide singletons: one RetrievalService, one set of documents-by-id maps."""
from __future__ import annotations

from app.config import DEFAULT_WORKSPACE
from app.retrieval import RetrievalService
from app.seed.corpus import DOCUMENTS

retrieval_service: RetrievalService = RetrievalService()

DOCUMENTS_BY_ID = {d["id"]: d for d in DOCUMENTS}

KNOWN_WORKSPACES = {DEFAULT_WORKSPACE}
