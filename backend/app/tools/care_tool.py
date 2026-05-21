from langchain_core.tools import tool


RED_FLAG_KEYWORDS = [
    "douleur thoracique",
    "essoufflement",
    "confusion",
    "malaise",
    "sang",
    "aggravation",
    "vertige",
]

NEGATION_PREFIXES = [
    "pas de",
    "pas d",
    "aucun",
    "aucune",
    "sans",
    "non",
    "ni",
]


def _normalize_text(text: str) -> str:
    return " ".join(text.lower().replace("'", " ").split())


def has_positive_keyword(text: str, keyword: str) -> bool:
    normalized_text = _normalize_text(text)
    normalized_keyword = _normalize_text(keyword)

    if normalized_keyword not in normalized_text:
        return False

    for prefix in NEGATION_PREFIXES:
        negated_form = f"{prefix} {normalized_keyword}"
        if negated_form in normalized_text:
            return False

    return True


def has_red_flag_signal(text: str) -> bool:
    return any(has_positive_keyword(text, keyword) for keyword in RED_FLAG_KEYWORDS)


@tool("build_intermediate_care")
def build_intermediate_care(symptom_summary: str) -> str:
    """Produit une recommandation intermediaire prudente et non definitive."""
    if has_red_flag_signal(symptom_summary):
        return (
            "Recommandation intermediaire : evaluation medicale rapide recommandee. "
            "Surveiller les symptomes de pres, limiter les efforts et consulter sans tarder "
            "en cas d'aggravation ou de detresse respiratoire."
        )

    return (
        "Recommandation intermediaire : repos, hydratation, surveillance des symptomes "
        "et consultation medicale si la fievre, la douleur ou la gene respiratoire augmentent."
    )
