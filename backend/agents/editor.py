
import json
import re

from backend.schemas.exhibit import SuggestedCorrection
from backend.services.llm_service import generate_text


ALLOWED_SECTIONS = {
    "scientific_basis",
    "working_principle",
    "future_impact",
    "limitations",
}


def has_future_specific_evidence(research_results):
    """
    Check whether retrieved research contains explicit
    evidence about future developments.

    Current technological capabilities and limitations
    alone are not sufficient.
    """

    if not research_results:
        return False

    research_data = research_results.get(
        "research_results",
        research_results
    )

    future_results = research_data.get(
        "future_impact",
        {}
    ).get("real_knowledge", [])

    future_markers = re.compile(
        r"\b(future|upcoming|long[- ]term|"
        r"in the coming years|by 20\d{2})\b",
        re.IGNORECASE
    )

    prediction_markers = re.compile(
        r"\b(will|expected to|projected to|"
        r"anticipated to|forecast to|likely to|"
        r"may lead to|could lead to|"
        r"is expected|is projected)\b",
        re.IGNORECASE
    )

    for result in future_results:

        content = result.get("content", "")

        # Check each passage independently.
        passages = re.split(r"\n\s*\n", content)

        for passage in passages:

            has_future = bool(
                future_markers.search(passage)
            )

            has_prediction = bool(
                prediction_markers.search(passage)
            )

            if has_future and has_prediction:
                return True

    return False


def build_editor_prompt(
    exhibit,
    verification_report,
    evidence_items,
    research_results=None
):
    """
    Build the prompt used by the Editor Agent.

    The Editor receives:
    - The original exhibit
    - The verification report
    - Evidence selected by the verifier
    - Additional research results
    """

    exhibit_data = exhibit.model_dump()
    verification_data = verification_report.model_dump()

    # --------------------------------------------------
    # 1. Collect evidence accepted by the Verifier
    # --------------------------------------------------

    verified_evidence = []

    for verification in verification_report.verifications:

        if verification.support_level == "unverified":
            continue

        for index in verification.supporting_evidence_indices:

            if index < 0 or index >= len(evidence_items):
                continue

            evidence = evidence_items[index]

            # Only use evidence belonging to this exact claim.
            if evidence.claim != verification.claim:
                continue

            verified_evidence.append({
                "claim": evidence.claim,
                "evidence_text": evidence.evidence_text,
                "source": evidence.source,
                "research_area": evidence.research_area,
                "support_level": verification.support_level,
                "explanation": verification.explanation
            })

    # --------------------------------------------------
    # 2. Collect additional research
    # --------------------------------------------------

    research_data = {}

    if research_results:
        research_data = research_results.get(
            "research_results",
            research_results
        )

    additional_research = {}

    for section in [
        "scientific_basis",
        "working_principle",
        "limitations",
        "future_impact"
    ]:

        area_results = research_data.get(section, {})

        real_knowledge = area_results.get(
            "real_knowledge",
            []
        )

        additional_research[section] = [
            {
                "source": result.get("source"),
                "content": result.get("content")
            }
            for result in real_knowledge
        ]

    # --------------------------------------------------
    # 3. Check future-specific evidence
    # --------------------------------------------------

    future_evidence_available = has_future_specific_evidence(
        research_results
    )

    print(
        "Future-specific evidence available:",
        future_evidence_available
    )

    # --------------------------------------------------
    # 4. Build the prompt
    # --------------------------------------------------

    prompt = f"""
You are the Editor Agent of a futuristic technology museum.

Your task is to identify missing or weak information in an
exhibit and propose scientifically grounded corrections.

You must NOT modify the original exhibit directly.
You only propose corrections for human review.

ORIGINAL EXHIBIT:

{json.dumps(exhibit_data, indent=2)}

VERIFICATION REPORT:

{json.dumps(verification_data, indent=2)}

VERIFIED EVIDENCE:

{json.dumps(verified_evidence, indent=2)}

ADDITIONAL RESEARCH:

{json.dumps(additional_research, indent=2)}

FUTURE EVIDENCE CHECK:

Future-specific evidence available:
{future_evidence_available}

YOUR TASK:

Review the exhibit and propose corrections when there is
sufficient supporting information.

You may propose corrections for these sections only:

- scientific_basis
- working_principle
- future_impact
- limitations

RULES:

1. Do not invent scientific facts, technologies, sources or results.

2. Use verified evidence and relevant research to support corrections.

3. Do not treat unverified claims as established facts.

4. Preserve the original concept_type.
   Never present fictional inventions as real technologies.

5. If a section is missing, propose a correction only when
   sufficient relevant evidence is available.

6. If a section already contains useful information, do not
   replace it unnecessarily.

7. Distinguish current applications from potential future impact.

8. Current applications describe capabilities demonstrated
   by existing technologies.

9. Future impact describes possible future developments.
   Do not present current benefits as future predictions.

10. Future impact requires evidence specifically discussing
    future developments, expected advances, or future scenarios.

11. Evidence describing current benefits of assistive robotics
    must not be used to generate future impact predictions.

12. If research only describes existing technologies and their
    current benefits, do not propose a future_impact correction.

13. Never generate predictions simply by adding words such as
    "expected", "will", "further" or "in the future" to current
    technological capabilities.

14. If the FUTURE EVIDENCE CHECK is False, you MUST NOT
    propose a future_impact correction.

15. Do not include corrections for sections that do not need
    improvement.

16. If no correction is justified, return an empty list.

RETURN FORMAT:

Return ONLY valid JSON with this exact structure:

{{
    "suggested_corrections": [
        {{
            "affected_section": "scientific_basis",
            "original_text": null,
            "proposed_text": "Proposed corrected content.",
            "explanation": "Why this correction is supported."
        }}
    ]
}}

Do not include Markdown code fences or additional text.
"""

    return prompt


def validate_corrections(
    exhibit,
    corrections,
    research_results=None
):
    """
    Validate proposed corrections before accepting them.

    The original exhibit is never modified.
    """

    accepted_corrections = []
    corrected_sections = set()

    # Check future evidence once before processing corrections.
    future_evidence_available = has_future_specific_evidence(
        research_results
    )

    for correction in corrections:

        if not isinstance(correction, dict):
            print("Rejected correction: invalid correction format")
            continue

        section = correction.get("affected_section")

        # --------------------------------------------------
        # 1. Validate the section
        # --------------------------------------------------

        if section not in ALLOWED_SECTIONS:
            print(
                f"Rejected correction: invalid section {section}"
            )
            continue

        if section in corrected_sections:
            print(
                f"Rejected correction: duplicate section {section}"
            )
            continue

        # --------------------------------------------------
        # 2. Validate future-specific evidence
        # --------------------------------------------------

        if section == "future_impact":

            if not future_evidence_available:
                print(
                    "Rejected correction: no future-specific "
                    "research evidence available."
                )
                continue

        # --------------------------------------------------
        # 3. Get the original exhibit value
        # --------------------------------------------------

        expected_original = getattr(exhibit, section, None)

        if expected_original is None:
            expected_original = ""

        elif isinstance(expected_original, list):
            expected_original = "\n".join(
                str(item) for item in expected_original
            )

        else:
            expected_original = str(expected_original)

        # --------------------------------------------------
        # 4. Normalize the received original value
        # --------------------------------------------------

        received_original = correction.get("original_text")

        if received_original is None:
            received_original = ""

        elif isinstance(received_original, list):
            received_original = "\n".join(
                str(item) for item in received_original
            )

        else:
            received_original = str(received_original)

        # Handle Gemini returning "[]" for an empty list.
        if received_original.strip() == "[]":
            if isinstance(
                getattr(exhibit, section, None),
                list
            ):
                received_original = ""

        # --------------------------------------------------
        # 5. Compare original values
        # --------------------------------------------------

        if received_original.strip() != expected_original.strip():
            print(
                f"Rejected correction: original text mismatch "
                f"for {section}"
            )
            continue

        # --------------------------------------------------
        # 6. Validate proposed text and explanation
        # --------------------------------------------------

        proposed_text = correction.get("proposed_text")
        explanation = correction.get("explanation")

        if not isinstance(proposed_text, str):
            print(
                f"Rejected correction: invalid proposed text "
                f"for {section}"
            )
            continue

        if not proposed_text.strip():
            print(
                f"Rejected correction: empty proposed text "
                f"for {section}"
            )
            continue

        if not isinstance(explanation, str) or not explanation.strip():
            print(
                f"Rejected correction: missing explanation "
                f"for {section}"
            )
            continue

        # --------------------------------------------------
        # 7. Create a validated correction
        # --------------------------------------------------

        accepted_corrections.append(
            SuggestedCorrection(
                affected_section=section,
                original_text=expected_original,
                proposed_text=proposed_text.strip(),
                explanation=explanation.strip()
            )
        )

        corrected_sections.add(section)

    return accepted_corrections


def edit_exhibit(
    exhibit,
    verification_report,
    evidence_items,
    research_results=None
):
    """
    Run the Editor Agent.

    Returns the original exhibit with validated suggestions.
    It does not apply corrections automatically.
    """

    print("\n========== EDITOR AGENT ==========")

    # --------------------------------------------------
    # 1. Build prompt
    # --------------------------------------------------

    prompt = build_editor_prompt(
        exhibit,
        verification_report,
        evidence_items,
        research_results
    )

    # --------------------------------------------------
    # 2. Generate suggestions
    # --------------------------------------------------

    response = generate_text(prompt)

    print("\n========== EDITOR RAW RESPONSE ==========")
    print(response)

    # --------------------------------------------------
    # 3. Parse JSON
    # --------------------------------------------------

    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):

        cleaned_response = cleaned_response.split(
            "```",
            2
        )[1]

        if cleaned_response.startswith("json"):
            cleaned_response = cleaned_response[4:]

    try:
        editor_result = json.loads(cleaned_response)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Editor returned invalid JSON: {error}"
        )

    if not isinstance(editor_result, dict):
        raise ValueError(
            "Editor response must be a JSON object."
        )

    corrections = editor_result.get(
        "suggested_corrections",
        []
    )

    if not isinstance(corrections, list):
        raise ValueError(
            "suggested_corrections must be a list."
        )

    # --------------------------------------------------
    # 4. Validate suggestions
    # --------------------------------------------------

    print("\n========== EDITOR VALIDATION ==========")
    print("Received suggestions:", len(corrections))

    accepted_corrections = validate_corrections(
        exhibit,
        corrections,
        research_results
    )

    print(
        "Accepted suggestions:",
        len(accepted_corrections)
    )

    # --------------------------------------------------
    # 5. Attach suggestions without modifying original data
    # --------------------------------------------------

    exhibit.suggested_corrections = accepted_corrections

    if accepted_corrections:
        exhibit.review_status = "needs_review"

    print("Original exhibit content preserved.")

    return exhibit
