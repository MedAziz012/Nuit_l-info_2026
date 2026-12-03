
from backend.agents.analyzer import analyze_exhibit
from backend.agents.researcher import research_exhibit
from backend.agents.evidence_mapper import map_evidence
from backend.agents.verifier import verify_exhibit
from backend.agents.synthesizer import synthesize_exhibit
from backend.agents.editor import edit_exhibit

# 1. Create a fictional exhibit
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


# 2. Analyze
exhibit = analyze_exhibit(exhibit_data)

# 3. Research
research_results = research_exhibit(exhibit)

# 4. Map evidence
evidence_items = map_evidence(exhibit, research_results)

# 5. Verify
verification_report = verify_exhibit(
    exhibit,
    evidence_items
)
# 6. Generate proposed corrections
exhibit = edit_exhibit(
    exhibit,
    verification_report,
    evidence_items,
    research_results
)
# 7. Synthesize
synthesis = synthesize_exhibit(
    exhibit,
    verification_report,
    evidence_items,
    research_results
)


print("\n========== SYNTHESIZED EXHIBIT ==========")
print(synthesis)
