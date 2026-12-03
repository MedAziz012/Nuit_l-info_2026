
from backend.agents.analyzer import analyze_exhibit
from backend.agents.researcher import research_exhibit
from backend.agents.evidence_mapper import map_evidence
from backend.agents.verifier import verify_exhibit
from backend.agents.editor import edit_exhibit


# ======================================================
# 1. ORIGINAL EXHIBIT
# ======================================================

test_data = {
    "title": "WalkAssist",
    "category": "health",
    "description": (
        "A wearable robotic system designed to "
        "help people with mobility difficulties."
    ),
    "working_principle": (
        "Uses sensors and actuators to assist movement."
    ),
    "scientific_basis": "",
    "future_impact": None,
    "limitations": [],
    "concept_type": "fictional"
}


# ======================================================
# 2. ANALYZER
# ======================================================

exhibit = analyze_exhibit(test_data)

print("\n========== ANALYZER ==========")
print("Missing information:", exhibit.missing_information)

print("Inconsistencies:", len(exhibit.inconsistencies))


# ======================================================
# 3. RESEARCHER
# ======================================================

research_results = research_exhibit(exhibit)

print("\n========== RESEARCHER ==========")

for area, results in research_results["research_results"].items():

    print(f"\nResearch area: {area}")

    print(
        "Real knowledge:",
        len(results["real_knowledge"])
    )

    print(
        "Fictional knowledge:",
        len(results["fictional_knowledge"])
    )


# ======================================================
# 4. EVIDENCE MAPPER
# ======================================================

evidence_items = map_evidence(
    exhibit,
    research_results
)

print("\n========== EVIDENCE MAPPER ==========")
print("Total evidence items:", len(evidence_items))

for index, item in enumerate(evidence_items):

    print(f"\nEvidence #{index}")
    print("Claim:", item.claim)
    print("Research area:", item.research_area)
    print("Source:", item.source)
    print("Evidence:", item.evidence_text[:200])


# ======================================================
# 5. VERIFIER
# ======================================================

verification_report = verify_exhibit(
    exhibit,
    evidence_items
)

print("\n========== VERIFIER ==========")

print(
    verification_report.model_dump_json(indent=4)
)


# ======================================================
# 6. EDITOR INPUT
# ======================================================

print("\n========== EDITOR INPUT ==========")

print("\nMissing information:")

for field in exhibit.missing_information:
    print("-", field)

print("\nVerified evidence:")

for index, item in enumerate(evidence_items):
    print(
        f"#{index} | {item.research_area} | "
        f"{item.evidence_text[:150]}"
    )

print("\nResearch available for missing sections:")

for area, results in research_results["research_results"].items():
    print(
        f"{area}: "
        f"{len(results['real_knowledge'])} real knowledge chunks"
    )


# ======================================================
# 7. EDITOR
# ======================================================

edited_exhibit = edit_exhibit(
    exhibit,
    verification_report,
    evidence_items,
    research_results
)


# ======================================================
# 8. EDITOR RESULTS
# ======================================================

print("\n========== EDITOR RESULTS ==========")

print(
    edited_exhibit.model_dump_json(indent=4)
)


# ======================================================
# 9. SUGGESTED CORRECTIONS
# ======================================================

print("\n========== SUGGESTED CORRECTIONS ==========")

if not edited_exhibit.suggested_corrections:

    print("No corrections suggested.")

else:

    for index, correction in enumerate(
        edited_exhibit.suggested_corrections,
        start=1
    ):

        print(f"\nCorrection #{index}")

        print("Section:", correction.affected_section)
        print("Original:", correction.original_text)
        print("Proposed:", correction.proposed_text)
        print("Explanation:", correction.explanation)


# ======================================================
# 10. ORIGINAL CONTENT PRESERVATION
# ======================================================

print("\n========== ORIGINAL CONTENT CHECK ==========")

print(
    "Original scientific basis:",
    exhibit.scientific_basis
)

print(
    "Original limitations:",
    exhibit.limitations
)

print(
    "Original future impact:",
    exhibit.future_impact
)

print("\nEditor test completed.")
