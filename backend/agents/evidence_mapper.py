from backend.schemas.exhibit import EvidenceItem


CLAIM_AREAS = (
    "description",
    "scientific_basis",
    "working_principle",
    "future_impact",
    "limitations",
)


def _claim_to_text(value):
    if value is None:
        return ""
    if isinstance(value, list):
        return "\n".join(str(item) for item in value if str(item).strip())
    return str(value).strip()


def map_evidence(exhibit, research_results):
    """
    Associate retrieved passages with the corresponding exhibit section.

    Retrieval is already semantic (ChromaDB). This stage deliberately does
    not discard a passage using a brittle keyword-overlap threshold; the
    Verifier decides whether each candidate actually supports the claim.
    """
    research_data = research_results.get("research_results", research_results)
    evidence_items = []
    seen = set()

    claims = {
        "description": _claim_to_text(exhibit.description),
        "scientific_basis": _claim_to_text(exhibit.scientific_basis),
        "working_principle": _claim_to_text(exhibit.working_principle),
        "future_impact": _claim_to_text(exhibit.future_impact),
        "limitations": _claim_to_text(exhibit.limitations),
    }

    for research_area in CLAIM_AREAS:
        claim = claims[research_area]
        if not claim:
            continue

        # Description is a broad claim; scientific-basis retrieval is the
        # closest evidence collection available for it.
        lookup_area = "scientific_basis" if research_area == "description" else research_area
        area_results = research_data.get(lookup_area, {})
        candidates = area_results.get("real_knowledge", [])

        # ChromaDB returns the most semantically relevant chunks first.
        for result in candidates[:4]:
            passage = str(result.get("content", "")).strip()
            source = str(result.get("source") or result.get("source_file") or "Unknown source")
            if not passage:
                continue

            key = (research_area, source, passage)
            if key in seen:
                continue
            seen.add(key)

            evidence_items.append(
                EvidenceItem(
                    claim=claim,
                    evidence_text=passage,
                    source=source,
                    research_area=research_area,
                    support_level="unverified",
                    explanation=(
                        "Candidate retrieved by semantic similarity. "
                        "Its actual support for the claim has not yet been verified."
                    ),
                )
            )

    print("Total candidate evidence items:", len(evidence_items))
    return evidence_items
