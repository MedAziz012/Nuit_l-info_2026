
from backend.schemas.exhibit import Exhibit


def normalize_value(value):
    """Convert an exhibit value into comparable text."""

    if value is None:
        return ""

    if isinstance(value, list):
        return "\n".join(str(item) for item in value)

    return str(value)


def update_missing_information(exhibit):
    """
    Recalculate missing information after applying decisions.
    """

    required_fields = [
        "title",
        "category",
        "description",
        "concept_type",
        "working_principle",
        "scientific_basis",
        "future_impact",
        "limitations",
    ]

    missing = []

    for field in required_fields:

        value = getattr(exhibit, field, None)

        if value is None:
            missing.append(field)

        elif isinstance(value, str) and not value.strip():
            missing.append(field)

        elif isinstance(value, list) and not value:
            missing.append(field)

    exhibit.missing_information = missing

    return exhibit


def apply_correction_decisions(
    exhibit: Exhibit,
    decisions: dict
) -> Exhibit:
    """
    Apply the user's decisions to pending corrections.

    Example:
        {
            "limitations": "accept",
            "future_impact": "reject"
        }

    Accepted corrections modify the exhibit.
    Rejected corrections leave the original content unchanged.
    Undecided corrections remain pending.
    """

    print("\n========== CORRECTION APPROVAL ==========")

    if not isinstance(decisions, dict):
        raise ValueError("Decisions must be a dictionary.")

    valid_decisions = {"accept", "reject"}

    for section, decision in decisions.items():

        if decision not in valid_decisions:
            raise ValueError(
                f"Invalid decision for {section}: {decision}"
            )

    pending_corrections = exhibit.suggested_corrections

    pending_sections = {
        correction.affected_section
        for correction in pending_corrections
    }

    # Prevent decisions for nonexistent suggestions.
    for section in decisions:

        if section not in pending_sections:
            raise ValueError(
                f"No pending correction exists for: {section}"
            )

    remaining_corrections = []
    accepted_sections = []
    rejected_sections = []

    for correction in pending_corrections:

        section = correction.affected_section
        decision = decisions.get(section)

        # No decision yet: keep the correction pending.
        if decision is None:
            remaining_corrections.append(correction)
            continue

        # --------------------------------------------------
        # ACCEPT CORRECTION
        # --------------------------------------------------

        if decision == "accept":

            current_value = normalize_value(
                getattr(exhibit, section, None)
            )

            expected_original = normalize_value(
                correction.original_text
            )

            # Prevent overwriting content that changed
            # after the suggestion was generated.
            if current_value.strip() != expected_original.strip():
                raise ValueError(
                    f"Cannot apply correction to {section}: "
                    "original content has changed."
                )

            proposed_text = correction.proposed_text.strip()

            # Limitations is a list[str] in the Exhibit schema.
            if section == "limitations":
                exhibit.limitations = [proposed_text]

            else:
                setattr(exhibit, section, proposed_text)

            accepted_sections.append(section)

            print(f"Accepted correction: {section}")

        # --------------------------------------------------
        # REJECT CORRECTION
        # --------------------------------------------------

        elif decision == "reject":

            rejected_sections.append(section)

            print(f"Rejected correction: {section}")

    # --------------------------------------------------
    # UPDATE PENDING CORRECTIONS
    # --------------------------------------------------

    exhibit.suggested_corrections = remaining_corrections

    # --------------------------------------------------
    # RECALCULATE MISSING INFORMATION
    # --------------------------------------------------

    update_missing_information(exhibit)

    # --------------------------------------------------
    # UPDATE REVIEW STATUS
    # --------------------------------------------------

    if (
        not exhibit.missing_information
        and not exhibit.inconsistencies
        and not exhibit.suggested_corrections
    ):
        exhibit.review_status = "approved"

    else:
        exhibit.review_status = "needs_review"

    print("\nAccepted sections:", accepted_sections)
    print("Rejected sections:", rejected_sections)
    print(
        "Remaining suggestions:",
        len(exhibit.suggested_corrections)
    )
    print(
        "Missing information:",
        exhibit.missing_information
    )
    print("Review status:", exhibit.review_status)

    return exhibit
