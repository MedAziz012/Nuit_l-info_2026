
from backend.services.llm_service import generate_text

response = generate_text(
    prompt="Explain in two sentences how robotic exoskeletons assist movement.",
    system_instruction="You are a technical research assistant."
)

print("========== GEMINI RESPONSE ==========")
print(response)
