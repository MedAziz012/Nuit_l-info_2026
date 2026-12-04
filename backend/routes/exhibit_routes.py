from uuid import uuid4
from typing import Any
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.agents.orchestrator import run_pipeline
from backend.agents.approval import apply_correction_decisions
from backend.agents.synthesizer import synthesize_exhibit


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/exhibits", tags=["Exhibits"])
EXHIBIT_SESSIONS = {}


class ApprovalRequest(BaseModel):
    run_id: str
    decisions: dict[str, str] = Field(default_factory=dict)


@router.post("/analyze")
def analyze_exhibit_endpoint(exhibit_data: dict[str, Any]):
    """Run the complete multi-agent pipeline."""
    try:
        result = run_pipeline(exhibit_data)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        logger.exception("DocAgent analysis pipeline failed")
        raise HTTPException(
            status_code=502,
            detail="The analysis service failed. Check the backend logs and try again.",
        ) from error

    run_id = str(uuid4())
    EXHIBIT_SESSIONS[run_id] = result

    exhibit = result["exhibit"]
    return {
        "success": True,
        "run_id": run_id,
        "exhibit": exhibit.model_dump(),
        "verification": result["verification_report"].model_dump(),
        "synthesis": result["synthesis"],
        "pending_corrections": [
            correction.model_dump()
            for correction in exhibit.suggested_corrections
        ],
    }


@router.post("/approve")
def approve_corrections_endpoint(request: ApprovalRequest):
    """Apply user decisions and refresh the structured synthesis."""
    result = EXHIBIT_SESSIONS.get(request.run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Exhibit session not found or expired.")

    try:
        updated_exhibit = apply_correction_decisions(
            result["exhibit"],
            request.decisions,
        )
        refreshed_synthesis = synthesize_exhibit(
            updated_exhibit,
            result["verification_report"],
            result["evidence_items"],
            result["research_results"],
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        logger.exception("DocAgent approval/synthesis failed")
        raise HTTPException(
            status_code=502,
            detail="Could not refresh the exhibit synthesis. Check backend logs.",
        ) from error

    result["exhibit"] = updated_exhibit
    result["synthesis"] = refreshed_synthesis
    EXHIBIT_SESSIONS[request.run_id] = result

    return {
        "success": True,
        "message": "Correction decisions processed.",
        "exhibit": updated_exhibit.model_dump(),
        "synthesis": refreshed_synthesis,
        "remaining_corrections": [
            correction.model_dump()
            for correction in updated_exhibit.suggested_corrections
        ],
        "missing_information": updated_exhibit.missing_information,
        "review_status": updated_exhibit.review_status,
    }
