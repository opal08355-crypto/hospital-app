from fastapi.testclient import TestClient

from backend.app.api import app


client = TestClient(app)


def test_complete_consultation_workflow() -> None:
    session_response = client.post("/sessions/start")
    assert session_response.status_code == 200
    thread_id = session_response.json()["thread_id"]

    start_response = client.post(
        "/consultation/start",
        json={
            "thread_id": thread_id,
            "initial_case": (
                "Patient de 47 ans avec toux, fievre legere et fatigue depuis trois jours, "
                "sans douleur thoracique."
            ),
        },
    )
    assert start_response.status_code == 200
    body = start_response.json()
    assert body["status"] == "waiting_input"
    assert body["pending_actions"][0]["kind"] == "patient_question"

    patient_answers = [
        "Les symptomes ont commence il y a trois jours.",
        "Oui, j'ai une petite fievre et de la toux.",
        "Non, pas de douleur thoracique ni vertiges.",
        "Je n'ai pas d'antecedent notable.",
        "La fatigue est stable, sans aggravation brutale.",
    ]

    for index, answer in enumerate(patient_answers):
        resume_response = client.post(
            "/consultation/resume",
            json={"thread_id": thread_id, "response": answer},
        )
        assert resume_response.status_code == 200
        body = resume_response.json()

        if index < 4:
            assert body["pending_actions"][0]["kind"] == "patient_question"
        else:
            assert body["pending_actions"][0]["kind"] == "physician_review"
            assert body["diagnostic_summary"]
            assert body["interim_care"]

    physician_response = client.post(
        "/consultation/resume",
        json={
            "thread_id": thread_id,
            "response": "Prescription symptomatique, hydratation et recontrole si aggravation.",
        },
    )
    assert physician_response.status_code == 200
    final_body = physician_response.json()
    assert final_body["status"] == "completed"
    assert "Ce systeme ne remplace pas une consultation medicale." in final_body["final_report"]

    report_response = client.get(f"/consultation/{thread_id}/report")
    assert report_response.status_code == 200


def test_benign_case_gets_prudent_non_urgent_intermediate_care() -> None:
    session_response = client.post("/sessions/start")
    assert session_response.status_code == 200
    thread_id = session_response.json()["thread_id"]

    start_response = client.post(
        "/consultation/start",
        json={
            "thread_id": thread_id,
            "initial_case": (
                "Patient de 26 ans avec irritation de gorge moderee, nez qui coule et etat general conserve "
                "depuis un jour, sans fievre ni gene respiratoire."
            ),
        },
    )
    assert start_response.status_code == 200

    patient_answers = [
        "Depuis hier.",
        "Non, pas de fievre ni toux importante.",
        "Non, pas de douleur thoracique ni fatigue intense.",
        "Aucun antecedent, aucun traitement.",
        "Non, rien d inquietant.",
    ]

    body = start_response.json()
    for answer in patient_answers:
        body = client.post(
            "/consultation/resume",
            json={"thread_id": thread_id, "response": answer},
        ).json()

    assert body["pending_actions"][0]["kind"] == "physician_review"
    assert "evaluation medicale rapide" not in body["interim_care"].lower()
