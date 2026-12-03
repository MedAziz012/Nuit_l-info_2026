
from backend.schemas.exhibit import Exhibit
from backend.agents.researcher import research_exhibit
from backend.agents.evidence_mapper import map_evidence

exhibit = Exhibit(
    title="WalkAssist",
    category="health",
    description="A wearable robotic system designed to help people with mobility difficulties.",
    working_principle="Uses sensors and actuators to assist movement.",
    scientific_basis="Uses assistive robotics and movement detection.",
    concept_type="fictional",
    evidence_status="unverified"
)

research_results = research_exhibit(exhibit)

evidence_items = map_evidence(
    exhibit,
    research_results["research_results"]
)

print("\n========== EVIDENCE MAPPER ==========")

for item in evidence_items:
    print("\nClaim:", item.claim)
    print("Source:", item.source)
    print("Evidence:", item.evidence_text)
    print("Research area:", item.research_area)
    print("Support:", item.support_level)
    print("Explanation:", item.explanation)
    