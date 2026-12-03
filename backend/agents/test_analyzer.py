
from backend.agents.analyzer import analyze_exhibit


test_data = {
    "title": "WalkAssist",
    "category": "health",
    "description": (
        "A wearable robotic system designed to "
        "help people with mobility difficulties."
    ),
    "working_principle": "Uses sensors and actuators to assist movement.",
    "scientific_basis": "",
    "future_impact": None,
    "limitations": [],
    "concept_type": "fictional"
}


exhibit = analyze_exhibit(test_data)

print("\n========== ANALYZER RESULTS ==========")
print(exhibit.model_dump_json(indent=4))
