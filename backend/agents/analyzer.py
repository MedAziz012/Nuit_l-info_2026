
from backend.schemas.exhibit import Exhibit, Finding


REQUIRED_FIELDS = [
    "title",
    "category",
    "description",
    "concept_type"
]


def analyze_exhibit(data: dict) -> Exhibit:
    """
    Validate an exhibit and identify missing information
    and basic inconsistencies.
    """

    exhibit = Exhibit(**data)

    missing_information = []
    inconsistencies = []

    # 1. Check required information
    for field in REQUIRED_FIELDS:
        value = getattr(exhibit, field, None)

        if not value or (isinstance(value, str) and not value.strip()):
            missing_information.append(field)

    # 2. Check optional but important sections
    important_sections = [
        "working_principle",
        "scientific_basis",
        "future_impact"
    ]

    for field in important_sections:
        value = getattr(exhibit, field)

        if not value or not value.strip():
            missing_information.append(field)

    # 3. Check fictional concept classification
    if exhibit.concept_type == "fictional":
        if not exhibit.description.strip():
            inconsistencies.append(
                Finding(
                    description=(
                        "A fictional exhibit must include "
                        "a description of the imagined invention."
                    ),
                    affected_section="description",
                    severity="high"
                )
            )

    # 4. Check whether limitations are provided
    if not exhibit.limitations:
        missing_information.append("limitations")

    # 5. Update the exhibit
    exhibit.missing_information = missing_information
    exhibit.inconsistencies = inconsistencies

    if missing_information or inconsistencies:
        exhibit.review_status = "needs_review"
    else:
        exhibit.review_status = "draft"

    return exhibit
