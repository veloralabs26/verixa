"""Pydantic schemas shared across routers, including the abstention contract."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class Citation(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    authority: str
    section: str
    page: int
    bbox: list[float] = Field(min_length=4, max_length=4)
    quoted_text: str
    language: str
    score: Optional[float] = None


class Claim(BaseModel):
    text: str
    citations: list[Citation]

    @field_validator("citations")
    @classmethod
    def must_have_citation(cls, v: list[Citation]) -> list[Citation]:
        if not v:
            raise ValueError(
                "A claim with zero citations is not permitted. VERIXA never asserts "
                "an uncited claim; return status=no_evidence instead."
            )
        return v


class Finding(BaseModel):
    claims: list[Claim]


class EvaluateFindingResponse(BaseModel):
    status: Literal["finding"] = "finding"
    finding: Finding
    confidence: float
    cell_status: str
    dimension: str
    node: str


class EvaluateNoEvidenceResponse(BaseModel):
    status: Literal["no_evidence"] = "no_evidence"
    reason: str
    nearest_evidence: list[Citation]
    corpus_gap_suggestion: str
    dimension: str
    node: str
