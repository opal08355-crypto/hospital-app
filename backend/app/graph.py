from __future__ import annotations

from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from .llm import MedicalLLMClient
from .state import MedicalState
from .tools.care_tool import has_red_flag_signal, has_positive_keyword
from .tools.mcp_client import CareMCPClient
from .tools.patient_tool import QUESTION_BANK, get_next_question


care_client = CareMCPClient()
medical_llm = MedicalLLMClient()
memory = MemorySaver()


def build_initial_state(initial_case: str, thread_id: str | None = None) -> MedicalState:
    return MedicalState(
        thread_id=thread_id or str(uuid4()),
        patient_context=initial_case,
        question_count=0,
        asked_questions=[],
        patient_answers=[],
        diagnostic_summary="",
        interim_care="",
        physician_treatment="",
        final_report="",
        next="diagnostic_agent",
        messages=[HumanMessage(content=initial_case)],
    )


def _detect_risk_level(text: str) -> str:
    if has_red_flag_signal(text):
        return "vigilance elevee"
    if has_positive_keyword(text, "fievre") or has_positive_keyword(text, "toux"):
        return "vigilance moderee"
    return "vigilance standard"


def _build_clinical_evidence_text(state: MedicalState) -> str:
    return f"{state.get('patient_context', '')} {' '.join(state.get('patient_answers', []))}".strip()


def _build_summary_fallback(state: MedicalState) -> str:
    risk_level = _detect_risk_level(_build_clinical_evidence_text(state))
    qa_pairs = []
    for index, question in enumerate(state.get("asked_questions", [])):
        answer = ""
        if index < len(state.get("patient_answers", [])):
            answer = state["patient_answers"][index]
        qa_pairs.append(f"Q{index + 1}: {question} | R: {answer}")

    joined_pairs = "\n".join(qa_pairs)
    return (
        "Synthese clinique preliminaire\n"
        f"Contexte initial : {state.get('patient_context', '')}\n"
        f"Niveau d'attention suggere : {risk_level}\n"
        "Elements recueillis pendant l'entretien :\n"
        f"{joined_pairs}\n"
        "Conclusion : orientation clinique preliminaire uniquement, a faire valider par un medecin."
    )


def _build_summary(state: MedicalState) -> str:
    fallback_summary = _build_summary_fallback(state)
    llm_summary = medical_llm.generate_diagnostic_summary(
        patient_context=state.get("patient_context", ""),
        risk_level=_detect_risk_level(_build_clinical_evidence_text(state)),
        asked_questions=list(state.get("asked_questions", [])),
        patient_answers=list(state.get("patient_answers", [])),
    )
    return llm_summary or fallback_summary


def _build_final_report_fallback(state: MedicalState) -> str:
    questions = state.get("asked_questions", [])
    answers = state.get("patient_answers", [])
    lines = []
    for index, question in enumerate(questions):
        answer = answers[index] if index < len(answers) else ""
        lines.append(f"- {question}\n  Reponse : {answer}")

    qa_block = "\n".join(lines)
    return (
        "RAPPORT FINAL DE CONSULTATION ACADEMIQUE\n\n"
        f"Contexte initial\n{state.get('patient_context', '')}\n\n"
        f"Questions et reponses\n{qa_block}\n\n"
        f"Synthese clinique preliminaire\n{state.get('diagnostic_summary', '')}\n\n"
        f"Recommandation intermediaire\n{state.get('interim_care', '')}\n\n"
        f"Validation medecin / conduite a tenir\n{state.get('physician_treatment', '')}\n\n"
        "Avertissement\nCe systeme ne remplace pas une consultation medicale."
    )


def _build_final_report(state: MedicalState) -> str:
    fallback_report = _build_final_report_fallback(state)
    llm_report = medical_llm.generate_final_report(
        patient_context=state.get("patient_context", ""),
        asked_questions=list(state.get("asked_questions", [])),
        patient_answers=list(state.get("patient_answers", [])),
        diagnostic_summary=state.get("diagnostic_summary", ""),
        interim_care=state.get("interim_care", ""),
        physician_treatment=state.get("physician_treatment", ""),
    )
    return llm_report or fallback_report


def supervisor_node(state: MedicalState) -> MedicalState:
    if state.get("question_count", 0) < len(QUESTION_BANK):
        next_step = "diagnostic_agent"
    elif not state.get("physician_treatment"):
        next_step = "physician_review"
    elif not state.get("final_report"):
        next_step = "report_agent"
    else:
        next_step = "finish"
    return {"next": next_step}


def diagnostic_agent_node(state: MedicalState) -> MedicalState:
    question_count = state.get("question_count", 0)

    if question_count >= len(QUESTION_BANK):
        if not state.get("diagnostic_summary"):
            summary = _build_summary(state)
            return {
                "diagnostic_summary": summary,
                "interim_care": care_client.get_intermediate_care(_build_clinical_evidence_text(state)),
            }
        return {}

    question = get_next_question(question_count)
    answer = interrupt(
        {
            "kind": "patient_question",
            "prompt": question,
            "question_number": question_count + 1,
        }
    )

    new_question_count = question_count + 1
    updated_questions = list(state.get("asked_questions", [])) + [question]
    updated_answers = list(state.get("patient_answers", [])) + [str(answer)]

    payload: MedicalState = {
        "question_count": new_question_count,
        "asked_questions": updated_questions,
        "patient_answers": updated_answers,
        "messages": [
            AIMessage(content=question),
            HumanMessage(content=str(answer)),
        ],
    }

    if new_question_count == len(QUESTION_BANK):
        summary = _build_summary(
            {
                **state,
                "asked_questions": updated_questions,
                "patient_answers": updated_answers,
            }
        )
        payload["diagnostic_summary"] = summary
        payload["interim_care"] = care_client.get_intermediate_care(
            _build_clinical_evidence_text(
                {
                    **state,
                    "patient_answers": updated_answers,
                }
            )
        )

    return payload


def physician_review_node(state: MedicalState) -> MedicalState:
    treatment = interrupt(
        {
            "kind": "physician_review",
            "prompt": "Le medecin doit ajouter une conduite a tenir ou un traitement.",
            "diagnostic_summary": state.get("diagnostic_summary", ""),
            "interim_care": state.get("interim_care", ""),
        }
    )
    return {
        "physician_treatment": str(treatment),
        "messages": [HumanMessage(content=f"Physician review: {treatment}")],
    }


def report_agent_node(state: MedicalState) -> MedicalState:
    return {"final_report": _build_final_report(state)}


def route_after_supervisor(state: MedicalState) -> str:
    next_step = state.get("next", "finish")
    if next_step == "finish":
        return END
    return next_step


builder = StateGraph(MedicalState)
builder.add_node("supervisor", supervisor_node)
builder.add_node("diagnostic_agent", diagnostic_agent_node)
builder.add_node("physician_review", physician_review_node)
builder.add_node("report_agent", report_agent_node)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route_after_supervisor,
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        END: END,
    },
)
builder.add_edge("diagnostic_agent", "supervisor")
builder.add_edge("physician_review", "supervisor")
builder.add_edge("report_agent", END)

# `graph` is the plain compiled graph exposed to LangGraph Studio / API tooling.
# `api_graph` keeps the in-memory checkpointer needed by the local FastAPI app.
graph = builder.compile()
api_graph = builder.compile(checkpointer=memory)
