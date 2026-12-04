from backend.schemas.exhibit import Exhibit


EDITABLE_SECTIONS = {
    "scientific_basis",
    "working_principle",
    "future_impact",
    "limitations",
}


def normalize_value(value):
    if value is None:
        return ""
    if isinstance(value, list):
        return "\n".join(str(item) for item in value)
    return str(value)


def update_missing_information(exhibit):
    required_fields = [
        "title", "category", "description", "concept_type",
        "working_principle", "scientific_basis", "future_impact",
        "limitations",
    ]
    missing = []
    for field in required_fields:
        value = getattr(exhibit, field, None)
        if value is None or (isinstance(value, str) and not value.strip()) or (isinstance(value, list) and not value):
            missing.append(field)
    exhibit.missing_information = missing
    return exhibit


def apply_correction_decisions(exhibit: Exhibit, decisions: dict) -> Exhibit:
    """Apply only explicitly accepted suggestions, after validating the whole request."""
    if not isinstance(decisions, dict):
        raise ValueError("Decisions must be a dictionary.")

    pending_by_section = {
        correction.affected_section: correction
        for correction in exhibit.suggested_corrections
    }

    for section, decision in decisions.items():
        if section not in pending_by_section:
            raise ValueError(f"No pending correction exists for: {section}")
        if section not in EDITABLE_SECTIONS:
            raise ValueError(f"Section is not editable: {section}")
        if decision not in {"accept", "reject"}:
            raise ValueError(f"Invalid decision for {section}: {decision}")

    # Preflight every accepted correction before mutating anything. This avoids
    # partially applying a batch if a later correction fails validation.
    for section, decision in decisions.items():
        if decision != "accept":
            continue
        correction = pending_by_section[section]
        current = normalize_value(getattr(exhibit, section, None))
        expected = normalize_value(correction.original_text)
        if current.strip() != expected.strip():
            raise ValueError(
                f"Cannot apply correction to {section}: original content has changed."
            )
        if not correction.proposed_text.strip():
            raise ValueError(f"Cannot apply an empty correction to {section}.")

    remaining = []
    for correction in exhibit.suggested_corrections:
        section = correction.affected_section
        decision = decisions.get(section)
        if decision is None:
            remaining.append(correction)
        elif decision == "accept":
            if section == "limitations":
                exhibit.limitations = [correction.proposed_text.strip()]
            else:
                setattr(exhibit, section, correction.proposed_text.strip())
        # Rejected corrections are intentionally discarded.

    exhibit.suggested_corrections = remaining
    update_missing_information(exhibit)

    if not exhibit.missing_information and not exhibit.inconsistencies and not remaining:
        exhibit.review_status = "approved"
    else:
        exhibit.review_status = "needs_review"

    return exhibit
