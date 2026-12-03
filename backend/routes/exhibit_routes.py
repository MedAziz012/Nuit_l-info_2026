
from uuid import uuid4
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.agents.orchestrator import run_pipeline
from backend.agents.approval import apply_correction_decisions


router = APIRouter(
    prefix="/api/exhibits",
    tags=["Exhibits"]
)

# Temporary in-memory storage.
# Later, we can replace this with a database.
EXHIBIT_SESSIONS = {}


class ApprovalRequest(BaseModel):
    run_id: str
    decisions: dict[str, str] = Field(default_factory=dict)


@router.post("/analyze")
def analyze_exhibit_endpoint(
    exhibit_data: dict[str, Any]
):
    """
    Run the complete multi-agent pipeline.
    """

    try:
        result = run_pipeline(exhibit_data)

        run_id = str(uuid4())

        # Store the actual pipeline result so approval
        # can update the same exhibit.
        EXHIBIT_SESSIONS[run_id] = result

        exhibit = result["exhibit"]
        verification = result["verification_report"]
        synthesis = result["synthesis"]

        return {
            "success": True,
            "run_id": run_id,
            "exhibit": exhibit.model_dump(),
            "verification": verification.model_dump(),
            "synthesis": synthesis,
            "pending_corrections": [
                correction.model_dump()
                for correction in exhibit.suggested_corrections
            ]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/approve")
def approve_corrections_endpoint(
    request: ApprovalRequest
):
    """
    Apply the user's correction decisions.
    """

    result = EXHIBIT_SESSIONS.get(request.run_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Exhibit session not found or expired."
        )

    exhibit = result["exhibit"]

    try:
        updated_exhibit = apply_correction_decisions(
            exhibit,
            request.decisions
        )

        return {
            "success": True,
            "message": "Correction decisions processed.",
            "exhibit": updated_exhibit.model_dump(),
            "remaining_corrections": [
                correction.model_dump()
                for correction in updated_exhibit.suggested_corrections
            ],
            "missing_information": updated_exhibit.missing_information,
            "review_status": updated_exhibit.review_status
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
