from __future__ import annotations

import os
from pathlib import Path


def _load_local_env() -> None:
    """Load key/value pairs from the local .env file if present."""
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key and key not in os.environ:
            os.environ[key] = value


class MedicalLLMClient:
    def __init__(self) -> None:
        _load_local_env()
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip() or "gpt-4.1-mini"

    def is_enabled(self) -> bool:
        return bool(self.api_key)

    def _generate_text(self, developer_prompt: str, user_prompt: str, max_tokens: int) -> str | None:
        if not self.is_enabled():
            return None

        try:
            from openai import OpenAI
        except Exception:
            return None

        try:
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "developer", "content": developer_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
                max_tokens=max_tokens,
            )
        except Exception:
            return None

        content = response.choices[0].message.content if response.choices else None
        if not content:
            return None
        return content.strip()

    def generate_diagnostic_summary(
        self,
        *,
        patient_context: str,
        risk_level: str,
        asked_questions: list[str],
        patient_answers: list[str],
    ) -> str | None:
        qa_lines = []
        for index, question in enumerate(asked_questions):
            answer = patient_answers[index] if index < len(patient_answers) else ""
            qa_lines.append(f"Q{index + 1}: {question} | R: {answer}")

        developer_prompt = (
            "Tu es un assistant medical academique. "
            "Tu rediges une synthese clinique preliminaire prudente en francais. "
            "Ne fournis jamais de diagnostic definitif. "
            "Utilise un ton clinique simple, prudent et structure."
        )
        user_prompt = (
            "Redige uniquement un texte brut avec exactement cette structure:\n"
            "Synthese clinique preliminaire\n"
            "Contexte initial : ...\n"
            "Niveau d'attention suggere : ...\n"
            "Elements recueillis pendant l'entretien :\n"
            "Q1: ... | R: ...\n"
            "...\n"
            "Conclusion : orientation clinique preliminaire uniquement, a faire valider par un medecin.\n\n"
            f"Contexte initial: {patient_context}\n"
            f"Niveau d'attention suggere: {risk_level}\n"
            "Questions et reponses:\n"
            + "\n".join(qa_lines)
        )
        return self._generate_text(developer_prompt, user_prompt, max_tokens=700)

    def generate_final_report(
        self,
        *,
        patient_context: str,
        asked_questions: list[str],
        patient_answers: list[str],
        diagnostic_summary: str,
        interim_care: str,
        physician_treatment: str,
    ) -> str | None:
        qa_lines = []
        for index, question in enumerate(asked_questions):
            answer = patient_answers[index] if index < len(patient_answers) else ""
            qa_lines.append(f"- {question}\n  Reponse : {answer}")

        developer_prompt = (
            "Tu es un assistant medical academique. "
            "Tu rediges un rapport final structure en francais. "
            "Tu dois rester prudent, ne pas fournir de diagnostic definitif, "
            "et conserver mot pour mot l'avertissement obligatoire."
        )
        user_prompt = (
            "Redige uniquement un texte brut avec exactement cette structure:\n"
            "RAPPORT FINAL DE CONSULTATION ACADEMIQUE\n\n"
            "Contexte initial\n"
            "...\n\n"
            "Questions et reponses\n"
            "...\n\n"
            "Synthese clinique preliminaire\n"
            "...\n\n"
            "Recommandation intermediaire\n"
            "...\n\n"
            "Validation medecin / conduite a tenir\n"
            "...\n\n"
            "Avertissement\n"
            "Ce systeme ne remplace pas une consultation medicale.\n\n"
            f"Contexte initial:\n{patient_context}\n\n"
            "Questions et reponses:\n"
            + "\n".join(qa_lines)
            + "\n\nSynthese clinique preliminaire:\n"
            + diagnostic_summary
            + "\n\nRecommandation intermediaire:\n"
            + interim_care
            + "\n\nValidation medecin / conduite a tenir:\n"
            + physician_treatment
        )
        return self._generate_text(developer_prompt, user_prompt, max_tokens=1100)
