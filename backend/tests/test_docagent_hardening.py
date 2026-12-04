from backend.agents.approval import apply_correction_decisions
from backend.agents.evidence_mapper import map_evidence
from backend.agents.verifier import expected_claims
from backend.schemas.exhibit import Exhibit, SuggestedCorrection


def make_exhibit():
    return Exhibit(
        title="Test exhibit",
        category="technologies",
        description="A test system uses sensors.",
        concept_type="fictional",
        scientific_basis="",
        working_principle="The system processes sensor signals.",
        future_impact="",
        limitations=["High cost."],
        suggested_corrections=[
            SuggestedCorrection(
                affected_section="scientific_basis",
                original_text="",
                proposed_text="Sensor systems rely on transducers and signal processing.",
                explanation="Candidate research supports these general principles.",
            )
        ],
    )


def test_expected_claims_includes_all_nonempty_sections():
    exhibit = make_exhibit()
    claims = expected_claims(exhibit)
    assert claims["description"]
    assert claims["working_principle"]
    assert claims["limitations"] == "High cost."
    assert claims["scientific_basis"] == ""
    assert claims["future_impact"] == ""


def test_evidence_mapper_preserves_semantic_candidates_without_keyword_gate():
    exhibit = make_exhibit()
    research = {
        "research_results": {
            "scientific_basis": {
                "real_knowledge": [
                    {
                        "content": "A transducer converts one form of energy into another.",
                        "source": "sensors.txt",
                    }
                ]
            }
        }
    }
    items = map_evidence(exhibit, research)
    assert len(items) == 1
    assert items[0].research_area == "scientific_basis"
    assert items[0].source == "sensors.txt"


def test_approval_applies_only_explicit_acceptance():
    exhibit = make_exhibit()
    updated = apply_correction_decisions(
        exhibit,
        {"scientific_basis": "accept"},
    )
    assert updated.scientific_basis.startswith("Sensor systems")
    assert updated.suggested_corrections == []


def test_approval_rejects_invalid_batch_without_partial_mutation():
    exhibit = make_exhibit()
    exhibit.suggested_corrections.append(
        SuggestedCorrection(
            affected_section="working_principle",
            original_text="wrong original",
            proposed_text="New principle",
            explanation="Test",
        )
    )
    before = exhibit.model_dump()
    try:
        apply_correction_decisions(
            exhibit,
            {
                "scientific_basis": "accept",
                "working_principle": "accept",
            },
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected stale original content to be rejected")

    assert exhibit.model_dump() == before
