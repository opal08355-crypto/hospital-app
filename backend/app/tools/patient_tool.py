from langchain_core.tools import tool


QUESTION_BANK = [
    "Depuis quand les symptomes ont-ils commence ?",
    "Avez-vous de la fievre, une toux ou une gene respiratoire ?",
    "Ressentez-vous une douleur thoracique, une fatigue intense ou des vertiges ?",
    "Avez-vous des antecedents medicaux ou prenez-vous un traitement regulier ?",
    "Y a-t-il eu une aggravation recente ou un signe qui vous inquiete particulierement ?",
]


@tool("ask_patient_question")
def ask_patient_question(question_index: int) -> str:
    """Retourne la prochaine question clinique a poser au patient."""
    if question_index < 0 or question_index >= len(QUESTION_BANK):
        return "Merci, la phase de questions est terminee."
    return QUESTION_BANK[question_index]


def get_next_question(question_index: int) -> str:
    return ask_patient_question.invoke({"question_index": question_index})

