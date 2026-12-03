
from backend.schemas.exhibit import Exhibit

from backend.agents.researcher import research_exhibit
from backend.agents.evidence_mapper import map_evidence
from backend.agents.verifier import verify_exhibit


# 1. Create a test exhibit
exhibit = Exhibit(
    title="WalkAssist",
    category="health",
    description=(
        "A wearable robotic system designed to "
        "help people with mobility difficulties."
    ),
    working_principle=(
        "Uses sensors and actuators to assist movement."
    ),
    scientific_basis=(
        "Uses assistive robotics and movement detection."
    ),
    concept_type="fictional",
    evidence_status="unverified"
)


# 2. Retrieve relevant knowledge
research_results = research_exhibit(exhibit)


# 3. Map claims to evidence
evidence_items = map_evidence(
    exhibit,
    research_results
)
print("\n========== EVIDENCE SENT TO VERIFIER ==========")

for index, item in enumerate(evidence_items):
    print(f"\nEvidence #{index}")
    print("Claim:", item.claim)
    print("Research area:", item.research_area)
    print("Source:", item.source)
    print("Text:", item.evidence_text)
print("\nTotal evidence items:", len(evidence_items))

# 4. Verify the evidence
verification_report = verify_exhibit(
    exhibit,
    evidence_items
)


# 5. Display the result
print("\n========== VERIFICATION REPORT ==========")

print(
    verification_report.model_dump_json(indent=4)
)
