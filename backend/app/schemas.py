from pydantic import BaseModel, Field


class SessionStartResponse(BaseModel):
    thread_id: str
    message: str


class ConsultationStartRequest(BaseModel):
    thread_id: str = Field(..., description="Identifiant de la session")
    initial_case: str = Field(..., min_length=10, description="Contexte initial du patient")


class ConsultationResumeRequest(BaseModel):
    thread_id: str
    response: str = Field(..., min_length=1, description="Reponse patient ou retour du medecin")


class PendingAction(BaseModel):
    kind: str
    prompt: str
    payload: dict = Field(default_factory=dict)


class ConsultationStateResponse(BaseModel):
    thread_id: str
    status: str
    question_count: int = 0
    patient_answers: list[str] = Field(default_factory=list)
    diagnostic_summary: str | None = None
    interim_care: str | None = None
    physician_treatment: str | None = None
    final_report: str | None = None
    pending_actions: list[PendingAction] = Field(default_factory=list)


class FinalReportResponse(BaseModel):
    thread_id: str
    final_report: str
