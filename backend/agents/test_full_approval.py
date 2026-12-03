
from backend.agents.orchestrator import run_pipeline
from backend.agents.approval import apply_correction_decisions


exhibit_data = {
    "title": "WalkAssist",
    "category": "health",
    "description": (
        "A wearable robotic system designed to help "
        "people with mobility difficulties."
    ),
    "working_principle": (
        "Uses sensors and actuators to assist movement."
    ),
    "scientific_basis": (
        "Uses assistive robotics and movement detection."
    ),
    "concept_type": "fictional"
}


# --------------------------------------------------
# 1. Run the complete pipeline
# --------------------------------------------------

result = run_pipeline(exhibit_data)

exhibit = result["exhibit"]


# --------------------------------------------------
# 2. Display pending corrections
# --------------------------------------------------

print("\n========== PENDING CORRECTIONS ==========")

for correction in exhibit.suggested_corrections:

    print("\nSection:", correction.affected_section)
    print("Original:", correction.original_text)
    print("Proposed:", correction.proposed_text)
    print("Explanation:", correction.explanation)


# --------------------------------------------------
# 3. Simulate user approval
# --------------------------------------------------

decisions = {
    "limitations": "accept"
}

updated_exhibit = apply_correction_decisions(
    exhibit,
    decisions
)


# --------------------------------------------------
# 4. Display updated exhibit
# --------------------------------------------------

print("\n========== APPROVED EXHIBIT ==========")

print(updated_exhibit.model_dump())


# --------------------------------------------------
# 5. Verify
# --------------------------------------------------

assert len(updated_exhibit.limitations) > 0

assert "limitations" not in updated_exhibit.missing_information

assert updated_exhibit.review_status == "needs_review"

print("\nFull approval integration test passed!")
