from uuid import uuid4

from fastapi import FastAPI, HTTPException
from langgraph.types import Command

from .graph import api_graph, build_initial_state
from .schemas import (
    ConsultationResumeRequest,
    ConsultationStartRequest,
    ConsultationStateResponse,
    FinalReportResponse,
    PendingAction,
    SessionStartResponse,
)


app = FastAPI(
    title="Clinic App API",
    version="0.1.0",
    description="API de demonstration pour un workflow medical multi-agents avec LangGraph.",
)

SESSIONS: set[str] = set()


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _ensure_session(thread_id: str) -> None:
    if thread_id not in SESSIONS:
        raise HTTPException(status_code=404, detail="Session introuvable")


def _extract_pending_actions(thread_id: str) -> list[PendingAction]:
    snapshot = api_graph.get_state(_config(thread_id))
    pending_actions: list[PendingAction] = []

    for interrupt_item in list(getattr(snapshot, "interrupts", []) or []):
        value = getattr(interrupt_item, "value", interrupt_item)
        if isinstance(value, dict):
            kind = value.get("kind", "input")
            prompt = value.get("prompt", "Une action utilisateur est requise.")
            payload = {k: v for k, v in value.items() if k not in {"kind", "prompt"}}
        else:
            kind = "input"
            prompt = str(value)
            payload = {}
        pending_actions.append(PendingAction(kind=kind, prompt=prompt, payload=payload))

    return pending_actions


def _build_state_response(thread_id: str) -> ConsultationStateResponse:
    snapshot = api_graph.get_state(_config(thread_id))
    values = dict(getattr(snapshot, "values", {}) or {})
    pending_actions = _extract_pending_actions(thread_id)

    status = "completed"
    if pending_actions:
        status = "waiting_input"
    elif not values.get("final_report"):
        status = "running"

    return ConsultationStateResponse(
        thread_id=thread_id,
        status=status,
        question_count=values.get("question_count", 0),
        patient_answers=values.get("patient_answers", []),
        diagnostic_summary=values.get("diagnostic_summary"),
        interim_care=values.get("interim_care"),
        physician_treatment=values.get("physician_treatment"),
        final_report=values.get("final_report"),
        pending_actions=pending_actions,
    )


@app.post("/sessions/start", response_model=SessionStartResponse)
def start_session() -> SessionStartResponse:
    thread_id = str(uuid4())
    SESSIONS.add(thread_id)
    return SessionStartResponse(
        thread_id=thread_id,
        message="Session creee. Vous pouvez maintenant lancer la consultation.",
    )


@app.post("/consultation/start", response_model=ConsultationStateResponse)
def start_consultation(request: ConsultationStartRequest) -> ConsultationStateResponse:
    _ensure_session(request.thread_id)
    api_graph.invoke(
        build_initial_state(request.initial_case, request.thread_id),
        config=_config(request.thread_id),
    )
    return _build_state_response(request.thread_id)


@app.post("/consultation/resume", response_model=ConsultationStateResponse)
def resume_consultation(request: ConsultationResumeRequest) -> ConsultationStateResponse:
    _ensure_session(request.thread_id)
    api_graph.invoke(Command(resume=request.response), config=_config(request.thread_id))
    return _build_state_response(request.thread_id)


@app.get("/consultation/{thread_id}", response_model=ConsultationStateResponse)
def get_consultation(thread_id: str) -> ConsultationStateResponse:
    _ensure_session(thread_id)
    return _build_state_response(thread_id)


@app.get("/consultation/{thread_id}/report", response_model=FinalReportResponse)
def get_final_report(thread_id: str) -> FinalReportResponse:
    _ensure_session(thread_id)
    state = _build_state_response(thread_id)
    if not state.final_report:
        raise HTTPException(status_code=404, detail="Rapport final non disponible")
    return FinalReportResponse(thread_id=thread_id, final_report=state.final_report)
