from backend.rag.retrieve import retrieve_knowledge


RELATED_CATEGORIES = {\n    "earth": ["earth", "technologies"],\n    "health": ["health", "technologies"],\n    "technologies": ["technologies", "health", "space"],\n    "space": ["space", "technologies", "earth"],\n    "human_connections": ["human_connections", "health", "technologies"],\n}\n\n\nCATEGORY_CONTEXT = {
    "earth": "Earth science, climate, geology, ecosystems and environmental systems",
    "health": "health science, medicine, biology, rehabilitation and human wellbeing",
    "technologies": "engineering, computing, electronics, materials and emerging technologies",
    "space": "astronomy, astrophysics, space engineering and planetary science",
    "human_connections": "communication, society, culture, psychology and human interaction",
}


def build_research_questions(exhibit):
    """Build research queries from the actual exhibit instead of a fixed topic."""
    category_context = CATEGORY_CONTEXT.get(
        exhibit.category,
        "relevant scientific and technical disciplines",
    )
    context = (
        f"Exhibit: {exhibit.title}. "
        f"Category: {exhibit.category} ({category_context}). "
        f"Description: {exhibit.description}. "
        f"Working principle: {exhibit.working_principle or 'Not provided'}."
    )

    return {
        "scientific_basis": (
            f"Identify established scientific principles and real technologies "
            f"relevant to the following exhibit. Separate demonstrated facts "
            f"from assumptions. {context}"
        ),
        "working_principle": (
            f"Find technical explanations, mechanisms, components and operating "
            f"principles relevant to this exhibit. Do not assume that a fictional "
            f"system has been built or tested. {context}"
        ),
        "future_impact": (
            f"Find credible research that explicitly discusses future directions, "
            f"forecasts, research roadmaps or anticipated developments relevant "
            f"to this exhibit. Distinguish projections from present-day capabilities. "
            f"{context}"
        ),
        "limitations": (
            f"Identify documented technical, practical, ethical, safety, cost, "
            f"accessibility or deployment limitations relevant to this exhibit. "
            f"Prefer documented constraints over speculation. {context}"
        ),
    }


def research_exhibit(exhibit):
    questions = build_research_questions(exhibit)
    research_results = {}

    for research_area, question in questions.items():
        print(f"\nResearching: {research_area}")

        real_results = retrieve_knowledge(
            question,
            n_results=6,
            source_type="real_knowledge",
            document_type="technical_reference",
            categories=RELATED_CATEGORIES.get(exhibit.category, [exhibit.category]),
        )

        # Fictional references are kept separate from real scientific evidence.
        fictional_results = []
        if exhibit.concept_type in {"fictional", "hypothetical", "unverified"}:
            fictional_results = retrieve_knowledge(
                f"{exhibit.title} {exhibit.description}",
                n_results=3,
                source_type="fictional_knowledge",
                document_type="fictional_invention",
            )

        research_results[research_area] = {
            "real_knowledge": real_results,
            "fictional_knowledge": fictional_results,
        }

        print("Real knowledge chunks:", len(real_results))
        print("Fictional context chunks:", len(fictional_results))

    return {
        "exhibit_title": exhibit.title,
        "category": exhibit.category,
        "concept_type": exhibit.concept_type,
        "research_results": research_results,
    }
