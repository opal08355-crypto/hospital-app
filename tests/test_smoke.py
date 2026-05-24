from backend.app.graph import _build_final_report, _build_summary, _detect_risk_level, build_initial_state
from backend.app.tools.care_tool import has_positive_keyword, has_red_flag_signal
from backend.app.tools.patient_tool import QUESTION_BANK


def test_question_bank_contains_five_questions() -> None:
    assert len(QUESTION_BANK) == 5


def test_risk_level_detects_red_flags() -> None:
    risk = _detect_risk_level("douleur thoracique avec essoufflement")
    assert risk == "vigilance elevee"


def test_negated_red_flags_are_not_detected_as_positive() -> None:
    text = "Pas de douleur thoracique, sans essoufflement et aucun malaise."
    assert has_positive_keyword(text, "douleur thoracique") is False
    assert has_red_flag_signal(text) is False


def test_summary_mentions_non_definitive_orientation() -> None:
    state = build_initial_state("Patient avec toux et fievre", "thread-test")
    state["asked_questions"] = QUESTION_BANK
    state["patient_answers"] = [
        "Depuis deux jours",
        "Oui, toux et fievre legere",
        "Pas de douleur thoracique",
        "Aucun antecedent",
        "Pas d'aggravation pour le moment",
    ]
    summary = _build_summary(state)
    assert "orientation clinique preliminaire" in summary.lower()


def test_final_report_keeps_question_answer_pairs() -> None:
    state = build_initial_state("Patient avec toux et fievre", "thread-test")
    state["asked_questions"] = QUESTION_BANK
    state["patient_answers"] = [
        "Depuis deux jours",
        "Oui, toux et fievre legere",
        "Pas de douleur thoracique",
        "Aucun antecedent",
        "Pas d'aggravation pour le moment",
    ]
    state["diagnostic_summary"] = "Synthese de test"
    state["interim_care"] = "Recommandation de test"
    state["physician_treatment"] = "Traitement de test"

    report = _build_final_report(state)

    assert "Depuis deux jours" in report
    assert "Oui, toux et fievre legere" in report
    assert "Ce systeme ne remplace pas une consultation medicale." in report
