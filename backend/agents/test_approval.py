
from backend.schemas.exhibit import (
    Exhibit,
    SuggestedCorrection
)

from backend.agents.approval import (
    apply_correction_decisions
)


# --------------------------------------------------
# 1. Create a sample exhibit
# --------------------------------------------------

exhibit = Exhibit(
    title="WalkAssist",
    category="health",
    description=(
        "A wearable robotic system designed to help "
        "people with mobility difficulties."
    ),
    working_principle=(
        "Uses sensors and actuators to assist movement."
    ),
    scientific_basis=(
        "Uses assistive robotics and movement detection."
    ),
    concept_type="fictional",
    future_impact=None,
    limitations=[],
    missing_information=[
        "future_impact",
        "limitations"
    ],
    review_status="needs_review"
)


# --------------------------------------------------
# 2. Add a pending correction
# --------------------------------------------------

exhibit.suggested_corrections = [

    SuggestedCorrection(
        affected_section="limitations",
        original_text="",
        proposed_text=(
            "Assistive robotic systems face challenges "
            "such as high costs, battery limitations, "
            "safety concerns and accessibility barriers."
        ),
        explanation=(
            "These limitations are supported by "
            "the retrieved research."
        )
    ),

    SuggestedCorrection(
        affected_section="future_impact",
        original_text="",
        proposed_text=(
            "Future developments may improve accessibility."
        ),
        explanation="Test correction."
    )
]


# --------------------------------------------------
# 3. Display before approval
# --------------------------------------------------

print("\n========== BEFORE APPROVAL ==========")

print(exhibit.model_dump())


# --------------------------------------------------
# 4. Apply user decisions
# --------------------------------------------------

decisions = {
    "limitations": "accept",
    "future_impact": "reject"
}

updated_exhibit = apply_correction_decisions(
    exhibit,
    decisions
)


# --------------------------------------------------
# 5. Display final exhibit
# --------------------------------------------------

print("\n========== AFTER APPROVAL ==========")

print(updated_exhibit.model_dump())

print("\n========== CHECKS ==========")

assert len(updated_exhibit.limitations) == 1

assert updated_exhibit.limitations[0].startswith(
    "Assistive robotic systems face challenges"
)

assert updated_exhibit.future_impact is None

assert "limitations" not in updated_exhibit.missing_information

assert "future_impact" in updated_exhibit.missing_information

assert len(updated_exhibit.suggested_corrections) == 0

assert updated_exhibit.review_status == "needs_review"

print("All approval tests passed!")
