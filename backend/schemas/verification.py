
from typing import Literal

from pydantic import BaseModel, Field


class ClaimVerification(BaseModel):
    claim: str

    research_area: str

    support_level: Literal[
        "supported",
        "partially_supported",
        "unverified"
    ]

    explanation: str

    supporting_evidence_indices: list[int] = Field(
        default_factory=list
    )

    unsupported_details: list[str] = Field(
        default_factory=list
    )


class VerificationReport(BaseModel):
    exhibit_title: str

    concept_type: Literal[
        "real",
        "fictional",
        "hypothetical",
        "unverified"
    ]

    verifications: list[ClaimVerification] = Field(
        default_factory=list
    )
