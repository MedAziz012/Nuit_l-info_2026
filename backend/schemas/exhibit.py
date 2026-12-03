
from typing import Literal
from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    title: str
    organization: str | None = None
    url: str | None = None


class Finding(BaseModel):
    description: str
    affected_section: str | None = None
    severity: Literal["low", "medium", "high"] = "medium"


class SuggestedCorrection(BaseModel):
    affected_section: str
    original_text: str
    proposed_text: str
    explanation: str


class Exhibit(BaseModel):
    # Basic information
    title: str
    category: Literal[
        "earth",
        "health",
        "technologies",
        "space",
        "human_connections"
    ]

    description: str

    # Technical information
    working_principle: str | None = None
    scientific_basis: str | None = None
    future_impact: str | None = None
    limitations: list[str] = Field(default_factory=list)

    # Classification
    concept_type: Literal[
        "real",
        "fictional",
        "hypothetical",
        "unverified"
    ]

    evidence_status: Literal[
        "supported",
        "partially_supported",
        "unverified"
    ] = "unverified"

    # Document analysis
    missing_information: list[str] = Field(default_factory=list)
    inconsistencies: list[Finding] = Field(default_factory=list)
    suggested_corrections: list[SuggestedCorrection] = Field(
        default_factory=list
    )

    # References and approval
    sources: list[SourceReference] = Field(default_factory=list)

    review_status: Literal[
        "draft",
        "needs_review",
        "approved"
    ] = "draft"

class EvidenceItem(BaseModel):
    claim: str
    evidence_text: str
    source: str
    research_area: str
    support_level: Literal[
        "supported",
        "partially_supported",
        "unverified",
    ]
    explanation: str