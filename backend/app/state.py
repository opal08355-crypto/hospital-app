from typing import Annotated, Literal
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages


class MedicalState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    thread_id: str
    patient_context: str
    question_count: int
    asked_questions: list[str]
    patient_answers: list[str]
    diagnostic_summary: str
    interim_care: str
    physician_treatment: str
    final_report: str
    next: Literal[
        "diagnostic_agent",
        "physician_review",
        "report_agent",
        "finish",
    ]
