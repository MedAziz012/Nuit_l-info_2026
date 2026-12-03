
import json
import re

from backend.services.llm_service import generate_text


def prepare_evidence(exhibit, verification_report, evidence_items):
    """Keep only evidence accepted by the Verifier."""

    verified_evidence = []

    for verification in verification_report.verifications:
        for index in verification.supporting_evidence_indices:

            if index < 0 or index >= len(evidence_items):
                continue

            evidence = evidence_items[index]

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

    return verified_evidence


def prepare_research_data(research_results):
    """Extract retrieved real-world knowledge."""

    if not research_results:
        return {}

    return research_results.get(
        "research_results",
        research_results
    )


def prepare_pending_corrections(exhibit):
    """Extract Editor proposals without approving them."""

    corrections = []

    for correction in exhibit.suggested_corrections:
        corrections.append({
            "affected_section": correction.affected_section,
            "original_text": correction.original_text,
            "proposed_text": correction.proposed_text,
            "explanation": correction.explanation
        })

    return corrections


def build_synthesis_prompt(
    exhibit,
    verification_report,
    evidence_items,
    research_results=None
):
    """Build the Synthesizer prompt."""

    exhibit_data = exhibit.model_dump()
    verification_data = verification_report.model_dump()

    verified_evidence = prepare_evidence(
        exhibit,
        verification_report,
        evidence_items
    )

    research_data = prepare_research_data(research_results)

    pending_corrections = prepare_pending_corrections(exhibit)

    context = {
        "exhibit": exhibit_data,
        "verification_report": verification_data,
        "verified_evidence": verified_evidence,
        "research_results": research_data,
        "pending_corrections": pending_corrections
    }

    prompt = f"""
You are the Synthesizer Agent of a futuristic technology museum.

Your responsibility is to produce a clear, structured and scientifically
responsible synthesis of a museum exhibit.

You receive:
1. The original exhibit.
2. The Verifier's report.
3. Evidence accepted by the Verifier.
4. Retrieved real-world research.
5. Corrections proposed by the Editor.

IMPORTANT:
- Do not modify the original exhibit.
- Do not approve or apply proposed corrections.
- Do not invent scientific facts.
- Do not treat fictional inventions as existing technologies.

========================
INPUT DATA
========================

{json.dumps(context, indent=4, ensure_ascii=False, default=str)}

========================
SYNTHESIS REQUIREMENTS
========================

1. OVERVIEW

Write a concise overview explaining what the exhibit is,
what it is designed to do, and who it is intended to help.

Preserve the original concept.

2. SCIENTIFIC BACKGROUND

Explain the real scientific and technological principles
related to the exhibit.

Use only information supported by verified evidence
and relevant research results.

If the exhibit is fictional, explain that its scientific
foundations may be based on real technologies without
claiming that the fictional invention itself exists.

3. WORKING PRINCIPLE

Explain how the exhibit is supposed to work.

Distinguish between the proposed working principle
and mechanisms demonstrated by existing technologies.

Do not claim that the fictional system has been tested.

4. CURRENT APPLICATIONS

List relevant technologies that already exist today.

Only include applications supported by the provided research.

Do not describe the fictional exhibit itself as an existing application.

5. POTENTIAL FUTURE IMPACT

Discuss possible future developments only when research
contains evidence specifically addressing future developments.

Current benefits are not proof of future developments.

If there is insufficient future-specific evidence,
return an empty string.

Never invent a future impact statement.

6. LIMITATIONS

IMPORTANT:
- Use only limitations already present in the ORIGINAL exhibit.
- Research and Editor proposals may be discussed in pending_corrections,
  but MUST NOT be applied to this field.
- If the original exhibit has no limitations, return an empty list.
- Do not copy proposed corrections into limitations.

7. EVIDENCE SUMMARY

Clearly distinguish between the exhibit itself and its
scientific foundations.

For fictional exhibits:
- Explicitly state that the invention is fictional.
- Explain that the invention itself has not been verified
  as a real existing system.
- Identify underlying principles supported by evidence.
- Do not imply that evidence for related technologies
  proves that the fictional invention works.

8. INFORMATION GAPS

Identify sections that still lack sufficient information
or supporting evidence.

IMPORTANT:
- Empty sections must remain information gaps.
- A proposed correction does NOT resolve an information gap.
- Do not remove a section from information_gaps merely
  because the Editor proposed a correction.
- Only an approved correction can resolve an information gap.
- If future impact lacks sufficient future-specific evidence,
  keep future_impact in information_gaps.

9. PENDING CORRECTIONS

Include exactly the corrections provided by the Editor.

These corrections have NOT been approved by the user.

Preserve their:
- affected_section
- original_text
- proposed_text
- explanation

Do not create additional corrections.
Do not apply any correction to the original exhibit.

========================
OUTPUT FORMAT
========================

Return ONLY valid JSON.

Use exactly this structure:

{{
    "title": "",
    "category": "",
    "concept_type": "",
    "overview": "",
    "scientific_background": "",
    "working_principle": "",
    "current_applications": [],
    "potential_future_impact": "",
    "limitations": [],
    "evidence_summary": "",
    "information_gaps": [],
    "pending_corrections": []
}}

Do not include Markdown code fences.
Do not include explanations outside the JSON.
"""

    return prompt


def clean_json_response(response):
    """Remove Markdown code fences."""

    response = response.strip()

    response = re.sub(
        r"^```(?:json)?\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    response = re.sub(
        r"\s*```$",
        "",
        response
    )

    return response.strip()


def validate_synthesis(synthesis, exhibit):
    """
    Validate synthesis and enforce the separation between
    original information and pending corrections.
    """

    required_fields = [
        "title",
        "category",
        "concept_type",
        "overview",
        "scientific_background",
        "working_principle",
        "current_applications",
        "potential_future_impact",
        "limitations",
        "evidence_summary",
        "information_gaps",
        "pending_corrections"
    ]

    for field in required_fields:
        if field not in synthesis:
            raise ValueError(
                f"Synthesis is missing required field: {field}"
            )

    # Preserve the original exhibit identity.
    synthesis["title"] = exhibit.title
    synthesis["category"] = exhibit.category
    synthesis["concept_type"] = exhibit.concept_type

    # Validate list fields.
    list_fields = [
        "current_applications",
        "limitations",
        "information_gaps",
        "pending_corrections"
    ]

    for field in list_fields:
        if not isinstance(synthesis[field], list):
            raise ValueError(
                f"Invalid synthesis field: {field} must be a list."
            )

    # Only corrections proposed by the Editor are included.
    # They remain pending user approval.
    pending_corrections = prepare_pending_corrections(exhibit)

    synthesis["pending_corrections"] = pending_corrections

    # CRITICAL:
    # Never apply pending corrections to original limitations.
    synthesis["limitations"] = list(exhibit.limitations or [])

    # Identify sections that are still empty in the original exhibit.
    section_values = {
        "scientific_basis": exhibit.scientific_basis,
        "working_principle": exhibit.working_principle,
        "future_impact": exhibit.future_impact,
        "limitations": exhibit.limitations
    }

    information_gaps = set(synthesis["information_gaps"])

    for section, value in section_values.items():

        is_empty = (
            not value
            or (
                isinstance(value, str)
                and not value.strip()
            )
            or (
                isinstance(value, list)
                and len(value) == 0
            )
        )

        if is_empty:
            information_gaps.add(section)

    # Pending corrections do not remove information gaps.
    synthesis["information_gaps"] = sorted(information_gaps)

    # Do not invent future impact without future-specific evidence.
    if not exhibit.future_impact:
        synthesis["potential_future_impact"] = ""

    return synthesis


def synthesize_exhibit(
    exhibit,
    verification_report,
    evidence_items,
    research_results=None
):
    """Main Synthesizer Agent function."""

    prompt = build_synthesis_prompt(
        exhibit,
        verification_report,
        evidence_items,
        research_results
    )

    response = generate_text(prompt)

    cleaned_response = clean_json_response(response)

    try:
        synthesis = json.loads(cleaned_response)

    except json.JSONDecodeError as error:
        print("\n========== SYNTHESIZER JSON ERROR ==========")
        print(cleaned_response)

        raise ValueError(
            "Synthesizer returned invalid JSON."
        ) from error

    synthesis = validate_synthesis(
        synthesis,
        exhibit
    )

    return synthesis
