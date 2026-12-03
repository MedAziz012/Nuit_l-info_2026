
from backend.schemas.exhibit import Exhibit
from backend.agents.researcher import research_exhibit


exhibit = Exhibit(
    title="WalkAssist",
    category="health",
    description="A wearable robotic system designed to help people with mobility difficulties.",
    working_principle="Uses sensors and actuators to assist movement.",
    concept_type="fictional",
    evidence_status="unverified"
)


results = research_exhibit(exhibit)

print("\nEXHIBIT:", results["exhibit_title"])
print("CONCEPT TYPE:", results["concept_type"])

for area, sources in results["research_results"].items():

    print(f"\n========== {area.upper()} ==========")

    for source_type, chunks in sources.items():

        print(f"\n--- {source_type} ---")

        for chunk in chunks:
            print("\nSource:", chunk["source"])
            print("Distance:", chunk["distance"])
            print(chunk["content"])
