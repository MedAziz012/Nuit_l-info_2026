from backend.schemas.exhibit import EvidenceItem

evidence = EvidenceItem(
    claim="WalkAssist uses sensors to detect movement.",
    evidence_text="Robotic exoskeletons use sensors to detect body movement.",
    source="technologies.txt",
    research_area="scientific_basis",
    support_level="supported",
    explanation="Existing robotic exoskeletons use movement sensors."
)

print(evidence.model_dump())
