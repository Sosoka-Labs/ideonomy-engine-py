"""Core data: reasoning profiles."""

from ideonomy.models import ReasoningProfile

# 8 reasoning profiles
profiles: list[ReasoningProfile] = [
    ReasoningProfile(
        id="technical",
        name="Technical Problem-Solving",
        description="For engineering, architecture, debugging, and system design problems.",
        division_themes=[
            "ANALYSES", "CAUSES", "SYSTEMS", "PATTERNS", "LIMITATIONS",
            "ALTERNATIVES", "PROCESSES", "BADS", "HIERARCHIES", "COMBINATIONS",
        ],
        keywords=[
            "build", "design", "architect", "debug", "fix", "implement", "code", "system",
            "performance", "scale", "optimize", "refactor", "deploy", "infrastructure",
            "database", "api", "server", "algorithm", "data structure", "cache",
        ],
    ),
    ReasoningProfile(
        id="creative",
        name="Creative Exploration",
        description="For brainstorming, ideation, art, design, and novel solutions.",
        division_themes=[
            "ANALOGIES", "COMBINATIONS", "OPPOSITES", "INVERSIONS", "TRANSFORMATIONS",
            "PERSPECTIVES", "ANOMALIES", "EXCELLENCES", "PATTERNS",
        ],
        keywords=[
            "create", "invent", "imagine", "brainstorm", "novel", "original", "art",
            "design", "idea", "inspire", "innovate", "creative", "generate", "new",
            "different", "fresh", "unconventional", "experiment",
        ],
    ),
    ReasoningProfile(
        id="strategic",
        name="Strategic Analysis",
        description="For planning, decision-making, competitive analysis, and long-term thinking.",
        division_themes=[
            "CHAINS-OF-CONSEQUENCES", "ALTERNATIVES", "CIRCUMSTANCES", "CHANGES",
            "LIMITATIONS", "CYCLES", "BADS", "EXCELLENCES", "DIFFERENCES", "FIRST PRINCIPLES",
        ],
        keywords=[
            "strategy", "plan", "decide", "choose", "compete", "market", "position",
            "growth", "risk", "opportunity", "advantage", "trade-off", "prioritize",
            "roadmap", "long-term", "invest", "resource", "allocate",
        ],
    ),
    ReasoningProfile(
        id="ethical",
        name="Ethical Reasoning",
        description="For moral dilemmas, values conflicts, and questions of right and wrong.",
        division_themes=[
            "OPPOSITES", "PERSPECTIVES", "CHAINS-OF-CONSEQUENCES", "FIRST PRINCIPLES",
            "PARADOXES", "COMMONALITIES", "DIFFERENCES", "EXCELLENCES", "BADS", "CIRCUMSTANCES",
        ],
        keywords=[
            "right", "wrong", "moral", "ethical", "should", "ought", "fair", "just",
            "value", "principle", "dilemma", "conscience", "harm", "benefit", "duty",
            "virtue", "sin", "responsible", "accountable",
        ],
    ),
    ReasoningProfile(
        id="diagnostic",
        name="Diagnostic Investigation",
        description="For debugging, root cause analysis, troubleshooting, and understanding failures.",
        division_themes=[
            "CAUSES", "BADS", "ANOMALIES", "PROCESSES", "CHAINS-OF-CONSEQUENCES",
            "PATTERNS", "SYSTEMS", "CHANGES", "CIRCUMSTANCES", "ANALYSES",
        ],
        keywords=[
            "debug", "diagnose", "troubleshoot", "broken", "failing", "error", "bug",
            "root cause", "investigate", "symptom", "why", "wrong", "regression",
            "incident", "outage", "crash", "unexpected",
        ],
    ),
    ReasoningProfile(
        id="interpersonal",
        name="Interpersonal & Communication",
        description="For relationship dynamics, communication challenges, team issues, and social problems.",
        division_themes=[
            "PERSPECTIVES", "COMMONALITIES", "DIFFERENCES", "OPPOSITES", "CIRCUMSTANCES",
            "PARADOXES", "ANALOGIES", "CHAINS-OF-CONSEQUENCES", "PATTERNS", "NETWORKS",
        ],
        keywords=[
            "team", "communicate", "relationship", "conflict", "collaborate", "trust",
            "feedback", "culture", "lead", "manage", "motivate", "hire", "negotiate",
            "persuade", "listen", "empathy", "misunderstand",
        ],
    ),
    ReasoningProfile(
        id="philosophical",
        name="Philosophical Inquiry",
        description="For deep questions about meaning, existence, knowledge, and fundamental nature.",
        division_themes=[
            "FIRST PRINCIPLES", "PARADOXES", "CONCEPTS", "ORIGINS", "OPPOSITES",
            "ANALOGIES", "TRANSFORMATIONS", "PERSPECTIVES", "EXCELLENCES", "ANOMALIES",
        ],
        keywords=[
            "meaning", "exist", "consciousness", "real", "truth", "knowledge", "believe",
            "purpose", "nature", "essence", "fundamental", "why", "being", "identity",
            "free will", "mind", "soul", "god", "universe", "philosophy",
        ],
    ),
    ReasoningProfile(
        id="general",
        name="General Reasoning",
        description="A balanced default profile covering the most universally useful divisions.",
        division_themes=[
            "ANALOGIES", "CAUSES", "ALTERNATIVES", "PATTERNS", "LIMITATIONS",
            "OPPOSITES", "CHAINS-OF-CONSEQUENCES", "FIRST PRINCIPLES",
        ],
        keywords=[],
    ),
]

# Quick lookup by id
profiles_by_id: dict[str, ReasoningProfile] = {
    p.id: p for p in profiles
}


def get_profile(id: str) -> ReasoningProfile:
    """Get profile by id, falling back to 'general'."""
    return profiles_by_id.get(id, profiles_by_id.get("general"))
