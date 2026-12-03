
from backend.rag.retrieve import retrieve_knowledge



def build_research_questions(exhibit):
    """
    Generate focused research questions for each aspect
    of the exhibit.
    """

    title = exhibit.title
    description = exhibit.description
    principle = exhibit.working_principle or ""

    return {
        "scientific_basis": (
            f"For the fictional invention {title}, identify existing "
            f"scientific principles and real technologies that could "
            f"make its concept plausible. Focus on assistive robotics, "
            f"mobility assistance, robotic exoskeletons and sensors. "
            f"Concept description: {description}"
        ),

        "working_principle": (
            f"Explain the engineering mechanisms that could operate "
            f"a wearable assistive robotic system. Focus on sensors, "
            f"actuators, motors, feedback control, movement detection "
            f"and human-robot interaction. "
            f"Proposed principle: {principle}"
        ),
        "future_impact": (
            f"Investigate the potential social and practical impact "
            f"of assistive robotics for people with mobility difficulties. "
            f"Focus on how robotic exoskeletons, assistive robotic arms, "
            f"rehabilitation robots and smart mobility systems can support "
            f"independence, daily activities, accessibility and social "
            f"participation. Also examine barriers to adoption, including "
            f"cost, availability, safety and professional support. "
            f"Separate benefits already demonstrated by existing systems "
            f"from possible future developments. Do not assume that "
            f"future benefits are guaranteed."
        ),
        "limitations": (
            f"Identify the technical and practical limitations of "
            f"wearable assistive robots and robotic mobility systems. "
            f"Focus on battery life, safety, stability, comfort, "
            f"cost, maintenance and user adaptation."
        )
    }


def research_exhibit(exhibit):
    questions = build_research_questions(exhibit)
    research_results = {}

    for research_area, question in questions.items():

        print(f"\nResearching: {research_area}")

        real_results = retrieve_knowledge(
            question,
            n_results=5,
            source_type="real_knowledge",
            document_type="technical_reference",
            categories=["health", "technologies"]
        )

        fictional_results = retrieve_knowledge(
            question,
            n_results=3,
            source_type="fictional_knowledge",
            document_type="fictional_invention",
            subject=exhibit.title.lower().replace(" ", "")
        )

        research_results[research_area] = {
            "real_knowledge": real_results,
            "fictional_knowledge": fictional_results
        }

        print("Real knowledge chunks:", len(real_results))
        print("Fictional knowledge chunks:", len(fictional_results))

    return {
        "exhibit_title": exhibit.title,
        "concept_type": exhibit.concept_type,
        "research_results": research_results
    }