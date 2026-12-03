
from backend.schemas.verification import (
    ClaimVerification,
    VerificationReport
)

verification = ClaimVerification(
    claim="Uses sensors and actuators to assist movement.",
    research_area="working_principle",
    support_level="supported",
    explanation="The evidence describes sensors and actuators used in assistive robotics.",
    supporting_evidence_indices=[0, 1],
    unsupported_details=[]
)

report = VerificationReport(
    exhibit_title="WalkAssist",
    concept_type="fictional",
    verifications=[verification]
)

print(report.model_dump_json(indent=4))
