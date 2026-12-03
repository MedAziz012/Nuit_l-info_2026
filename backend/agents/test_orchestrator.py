
from backend.agents.orchestrator import run_pipeline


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


result = run_pipeline(exhibit_data)


print("\n========== FINAL RESULTS ==========")

print("\nEXHIBIT:")
print(result["exhibit"].model_dump())

print("\nVERIFICATION:")
print(result["verification_report"].model_dump())

print("\nSYNTHESIS:")
print(result["synthesis"])
