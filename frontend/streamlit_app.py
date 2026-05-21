import requests
import streamlit as st


st.set_page_config(page_title="Clinic App", page_icon=":hospital:", layout="wide")

API_BASE_URL = st.sidebar.text_input("API base URL", "http://127.0.0.1:8000")


def api_post(path: str, payload: dict | None = None) -> dict:
    response = requests.post(f"{API_BASE_URL}{path}", json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


def api_get(path: str) -> dict:
    response = requests.get(f"{API_BASE_URL}{path}", timeout=30)
    response.raise_for_status()
    return response.json()


def api_get_safe(path: str) -> dict | None:
    try:
        return api_get(path)
    except requests.RequestException as exc:
        st.error(f"Erreur API: {exc}")
        return None


def api_post_safe(path: str, payload: dict | None = None) -> dict | None:
    try:
        return api_post(path, payload)
    except requests.RequestException as exc:
        st.error(f"Erreur API: {exc}")
        return None


if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "consultation" not in st.session_state:
    st.session_state.consultation = None


st.title("Workflow medical multi-agents")
st.caption("Demonstration academique avec LangGraph, FastAPI et MCP")


col_a, col_b = st.columns([1, 2])

with col_a:
    st.subheader("Ecran 1 - Saisie du cas initial")
    if st.button("Creer une session"):
        session = api_post_safe("/sessions/start")
        if session:
            st.session_state.thread_id = session["thread_id"]
            st.session_state.consultation = None

    if st.session_state.thread_id:
        st.code(st.session_state.thread_id, language="text")

    initial_case = st.text_area(
        "Cas patient initial",
        placeholder="Exemple: Patient de 42 ans avec toux, fievre legere et fatigue depuis 2 jours...",
        height=180,
    )

    if st.button("Demarrer la consultation", disabled=not st.session_state.thread_id):
        st.session_state.consultation = api_post_safe(
            "/consultation/start",
            {
                "thread_id": st.session_state.thread_id,
                "initial_case": initial_case,
            },
        )

    if st.button("Rafraichir l'etat", disabled=not st.session_state.thread_id):
        st.session_state.consultation = api_get_safe(f"/consultation/{st.session_state.thread_id}")

with col_b:
    st.subheader("Etat de la consultation")

    consultation = st.session_state.consultation
    if consultation:
        st.write(f"Statut : `{consultation['status']}`")
        st.write(f"Questions posees : `{consultation['question_count']}/5`")

        if consultation.get("diagnostic_summary"):
            st.markdown("### Ecran 4 - Rapport et synthese")
            st.markdown("**Synthese clinique preliminaire**")
            st.text(consultation["diagnostic_summary"])

        if consultation.get("interim_care"):
            st.markdown("**Recommandation intermediaire**")
            st.text(consultation["interim_care"])

        if consultation.get("physician_treatment"):
            st.markdown("**Retour medecin**")
            st.text(consultation["physician_treatment"])

        pending_actions = consultation.get("pending_actions", [])
        if pending_actions:
            action = pending_actions[0]

            if action["kind"] == "patient_question":
                st.markdown("### Ecran 2 - Questions / reponses patient")
                st.markdown("**Action requise**")
                st.write(action["prompt"])
                st.caption(f"Question {action['payload'].get('question_number', '?')}/5")
                answer = st.text_input("Reponse du patient", key=f"patient_answer_{consultation['question_count']}")
                if st.button("Envoyer la reponse"):
                    st.session_state.consultation = api_post_safe(
                        "/consultation/resume",
                        {
                            "thread_id": st.session_state.thread_id,
                            "response": answer,
                        },
                    )
                    st.rerun()

            if action["kind"] == "physician_review":
                st.markdown("### Ecran 3 - Revue medecin")
                st.markdown("**Action requise**")
                st.write(action["prompt"])
                st.caption("Le medecin valide la synthese et ajoute la conduite a tenir.")
                physician_note = st.text_area("Traitement / conduite a tenir", height=160)
                if st.button("Valider la revue medecin"):
                    st.session_state.consultation = api_post_safe(
                        "/consultation/resume",
                        {
                            "thread_id": st.session_state.thread_id,
                            "response": physician_note,
                        },
                    )
                    st.rerun()

        if consultation.get("final_report"):
            st.markdown("### Ecran 4 - Rapport final")
            st.markdown("**Rapport final**")
            st.text(consultation["final_report"])
    else:
        st.info("Cree une session puis demarre une consultation pour voir le workflow.")
