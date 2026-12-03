
import json

from backend.services.llm_service import generate_text
from backend.schemas.verification import VerificationReport


def build_verification_prompt(exhibit, evidence_items):
    """
    Build a prompt containing all exhibit claims
    and their candidate evidence.
    """

    claims = {
        "description": exhibit.description,
        "scientific_basis": exhibit.scientific_basis or "",
        "working_principle": exhibit.working_principle or ""
    }

    evidence_data = []

    for index, item in enumerate(evidence_items):
        evidence_data.append({
            "index": index,
            "claim": item.claim,
            "research_area": item.research_area,
            "evidence": item.evidence_text,
            "source": item.source
        })

    return f"""
You are a scientific evidence verification assistant.

EXHIBIT:
Title: {exhibit.title}
Concept type: {exhibit.concept_type}

CLAIMS TO VERIFY:
{json.dumps(claims, indent=2)}

AVAILABLE EVIDENCE:
{json.dumps(evidence_data, indent=2)}

RULES:

1. Return exactly one verification for every non-empty claim.
2. Use ONLY the provided evidence.
3. Never invent scientific facts or sources.
4. A fictional invention must remain fictional.
5. A fictional invention can use real scientific principles.

6. CRITICAL EVIDENCE INDEX RULE:
   Each evidence item has an index and belongs to a specific claim.
   You MUST only use evidence whose "claim" field exactly matches
   the claim currently being verified.

7. Never use evidence belonging to another claim,
   even if the evidence seems relevant.

8. Use "supported" only when evidence directly supports
   the essential details of a claim.

9. Use "partially_supported" when evidence supports
   only some details.

10. Use "unverified" when evidence is insufficient.

11. If no evidence supports a claim, use an empty list
    for supporting_evidence_indices.

12. Every evidence index must be a valid integer from the
    AVAILABLE EVIDENCE list.

13. Explain the verification decision and identify
    unsupported details.

Return ONLY a valid JSON object with the required structure.

{{
    "exhibit_title": "{exhibit.title}",
    "concept_type": "{exhibit.concept_type}",
    "verifications": [
        {{
            "claim": "Original claim",
            "research_area": "scientific_basis",
            "support_level": "unverified",
            "explanation": "Evidence is insufficient.",
            "supporting_evidence_indices": [],
            "unsupported_details": []
        }}
    ]
}}
"""


def verify_exhibit(exhibit, evidence_items):
    """
    Verify exhibit claims using Gemini and validate the result.
    """

    prompt = build_verification_prompt(
        exhibit,
        evidence_items
    )

    # Generate Gemini response
    gemini_response = generate_text(
        prompt=prompt,
        system_instruction=(
            "You are a careful scientific verification assistant. "
            "Never invent evidence or sources. "
            "Return only valid JSON."
        )
    )

    # Clean Markdown code fences if present
    cleaned_response = gemini_response.strip()

    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response.removeprefix("```json")
        cleaned_response = cleaned_response.removeprefix("```")
        cleaned_response = cleaned_response.removesuffix("```")
        cleaned_response = cleaned_response.strip()

    # Parse JSON
    try:
        data = json.loads(cleaned_response)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {gemini_response!r}"
        ) from error

    # Validate using Pydantic
    report = VerificationReport.model_validate(data)

    # Validate evidence indices
    for verification in report.verifications:
        for index in verification.supporting_evidence_indices:

            if index < 0 or index >= len(evidence_items):
                raise ValueError(
                    f"Invalid evidence index: {index}"
                )

    return validate_verification_report(
    exhibit,
    evidence_items,
    report
)

def validate_verification_report(exhibit, evidence_items, report):

    expected_claims = {
        claim
        for claim in [
            exhibit.description,
            exhibit.scientific_basis,
            exhibit.working_principle
        ]
        if claim and claim.strip()
    }

    verified_claims = [
        item.claim for item in report.verifications
    ]

    # Every claim must appear exactly once.
    if set(verified_claims) != expected_claims:
        raise ValueError(
            "Verification report is missing claims "
            "or contains unexpected claims."
        )

    if len(verified_claims) != len(set(verified_claims)):
        raise ValueError(
            "A claim appears more than once."
        )

    # Validate evidence references.
    for verification in report.verifications:

        for index in verification.supporting_evidence_indices:

            if index < 0 or index >= len(evidence_items):
                raise ValueError(
                    f"Invalid evidence index: {index}"
                )

            evidence = evidence_items[index]

            if evidence.claim != verification.claim:
                raise ValueError(
                    f"Evidence #{index} does not belong "
                    f"to claim: {verification.claim}"
                )

    # Preserve the fictional/real distinction.
    if report.concept_type != exhibit.concept_type:
        raise ValueError(
            "Verifier changed the exhibit concept type."
        )

    return report
