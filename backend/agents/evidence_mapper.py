import re
from backend.schemas.exhibit import EvidenceItem

STOP_WORDS = {
    "a", "an", "the", "is", "are", "and", "or",
    "to", "of", "in", "on", "for", "with", "that",
    "this", "it", "can", "could", "their", "its",
    "uses", "use", "using"
}
SYNONYMS = {
    "movement": "move",
    "movements": "move",
    "moving": "move",
    "detection": "detect",
    "detects": "detect",
    "sensors": "sensor",
    "actuators": "actuator",
    "robotics": "robot",
    "robotic": "robot",
    "assistive": "assist"
}

def tokenize(text):
    words = re.findall(r"[a-zA-Z]+", text.lower())

    return {
        SYNONYMS.get(word, word)
        for word in words
        if word not in STOP_WORDS
    }


def split_into_passages(text):
    passages = re.split(r"\n\s*\n", text)

    return [
        passage.strip()
        for passage in passages
        if passage.strip()
    ]


def calculate_relevance(claim, passage):
    claim_words = tokenize(claim)
    passage_words = tokenize(passage)

    if not claim_words:
        return 0

    common_words = claim_words.intersection(passage_words)

    return len(common_words) / len(claim_words)

def map_evidence(exhibit, research_results):

    evidence_items = []
    seen_evidence = set()

    claims = {
        "scientific_basis": exhibit.scientific_basis or "",
        "working_principle": exhibit.working_principle or "",
        "description": exhibit.description or ""
    }

    # Access the nested research results.
    research_data = research_results.get(
        "research_results",
        research_results
    )

    for research_area, claim in claims.items():

        if not claim.strip():
            continue

        # Description claims use scientific basis results for now.
        lookup_area = research_area

        if research_area == "description":
            lookup_area = "scientific_basis"

        area_results = research_data.get(
            lookup_area,
            {}
        )

        real_knowledge = area_results.get(
            "real_knowledge",
            []
        )

        print(f"\n========== {research_area} ==========")
        print("Retrieved chunks:", len(real_knowledge))

        candidates = []

        for result in real_knowledge:

            passages = split_into_passages(
                result["content"]
            )

            for passage in passages:

                score = calculate_relevance(
                    claim,
                    passage
                )

                print(f"Score: {score:.3f}")
                print(f"Source: {result['source']}")
                print(f"Passage: {passage[:150]}")

                if score >= 0.35:
                    candidates.append({
                        "score": score,
                        "passage": passage,
                        "source": result["source"]
                    })

        candidates.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        for candidate in candidates[:3]:

            evidence_key = (
                research_area,
                candidate["source"],
                candidate["passage"]
            )

            if evidence_key in seen_evidence:
                continue

            seen_evidence.add(evidence_key)

            evidence_items.append(
                EvidenceItem(
                    claim=claim,
                    evidence_text=candidate["passage"],
                    source=candidate["source"],
                    research_area=research_area,
                    support_level="unverified",
                    explanation=(
                        "Candidate passage selected through "
                        "preliminary keyword matching. "
                        "Scientific support requires verification."
                    )
                )
            )

    print("\nTotal evidence items:", len(evidence_items))

    return evidence_items
