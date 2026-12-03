
from backend.agents.analyzer import analyze_exhibit
from backend.agents.researcher import research_exhibit
from backend.agents.evidence_mapper import map_evidence
from backend.agents.verifier import verify_exhibit
from backend.agents.editor import edit_exhibit
from backend.agents.synthesizer import synthesize_exhibit


def run_pipeline(exhibit_data: dict) -> dict:
    """
    Run the complete DocAgent workflow.

    Analyzer → Researcher → Evidence Mapper
    → Verifier → Editor → Synthesizer
    """

    print("\n========== 1. ANALYZER ==========")
    exhibit = analyze_exhibit(exhibit_data)

    print("Exhibit analyzed:", exhibit.title)
    print("Missing information:", exhibit.missing_information)

    print("\n========== 2. RESEARCHER ==========")
    research_results = research_exhibit(exhibit)

    print("\n========== 3. EVIDENCE MAPPER ==========")
    evidence_items = map_evidence(
        exhibit,
        research_results
    )

    print("Evidence items:", len(evidence_items))

    print("\n========== 4. VERIFIER ==========")
    verification_report = verify_exhibit(
        exhibit,
        evidence_items
    )

    print(
        "Claims verified:",
        len(verification_report.verifications)
    )

    print("\n========== 5. EDITOR ==========")
    exhibit = edit_exhibit(
        exhibit,
        verification_report,
        evidence_items,
        research_results
    )

    print(
        "Proposed corrections:",
        len(exhibit.suggested_corrections)
    )

    print("\n========== 6. SYNTHESIZER ==========")
    synthesis = synthesize_exhibit(
        exhibit,
        verification_report,
        evidence_items,
        research_results
    )

    print("\n========== PIPELINE COMPLETED ==========")

    return {
        "exhibit": exhibit,
        "research_results": research_results,
        "evidence_items": evidence_items,
        "verification_report": verification_report,
        "synthesis": synthesis
    }
