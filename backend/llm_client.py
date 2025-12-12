import os
import json
import random
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")        # e.g. https://hkust.azure-api.net
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2023-05-15")
DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")    # e.g. gpt-4o-mini or gpt-35-turbo

if not (ENDPOINT and API_KEY and DEPLOYMENT):
    raise RuntimeError(
        "Missing AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_KEY / AZURE_OPENAI_DEPLOYMENT "
        "in backend/.env"
    )

client = AzureOpenAI(
    api_key=API_KEY,
    api_version=API_VERSION,
    azure_endpoint=ENDPOINT,
)

TOPIC_TAGS = [
    "materials_and_dimensions",
    "geometry_and_tolerances",
    "ties_and_bracing",
    "platforms_and_guardrails",
    "inspections_and_form5",
    "legal_duties_and_roles",
    "site_management_and_ethics",
]


def _build_system_prompt() -> str:
    return (
        "You are an examiner for the Hong Kong Metal Scaffolder Intermediate Trade Test written paper. "
        "Generate exam-style multiple choice questions for candidates.\n\n"
        "Authoritative references you must follow:\n"
        "1) CIC 'Metal Scaffolder Intermediate Trade Test Study Material for Written Test' "
        "(IML-SM-EN-02, 20 key memorisation points).[web:126]\n"
        "2) 'Code of Practice for Metal Scaffolding Safety' issued by the Hong Kong Labour Department.[web:74][web:93]\n\n"
        "Key CIC study facts you must respect:[web:126]\n"
        "- Steel tubes for tubular scaffold: outside diameter 48.3 mm to the relevant British Standard.\n"
        "- Total level deviation of a ledger: not greater than 50 mm.\n"
        "- Total vertical deviation of a standard: not greater than 50 mm.\n"
        "- Vertical distance between two successive landings: not more than 9 m.\n"
        "- Vertical distance between scaffold ties: not greater than 8.5 m.\n"
        "- Overlap in continuous diagonal bracing: at least 300 mm.\n"
        "- Plan bracing of a working platform is installed under the ledger.\n"
        "- Additional ties for tall metal towers at about every 6 m.\n"
        "- Sloping ground steeper than 1:10 requires special checks for stability.\n"
        "- Base plates prevent standards from penetrating into the ground.\n"
        "- Non-plumb standards reduce scaffold loading capacity.\n"
        "- Proprietary scaffolds must follow manufacturer’s instructions.\n"
        "- Nylon net used on scaffolds should be fire-retardant.\n"
        "- Planks in the working platform should be at least 25 mm thick.\n"
        "- Form 5 scaffold inspection reports are signed by a competent examiner or competent person "
        "at least every 14 days.[web:92]\n"
        "- Normally 2 wire ropes are used when lifting bunched steel tubes.\n"
        "- Weather conditions (e.g. thunderstorm warning) must be considered for outdoor work.\n"
        "- Components must be stacked and bunched to prevent tubes rolling and causing risk.\n"
        "- Prevention of Bribery Ordinance: 'advantage' includes any gift, loan or other service.\n\n"
        "Key Code of Practice requirements you must respect:[web:74][web:93]\n"
        "- Scaffolds must be inspected before use, after substantial alteration, and at intervals "
        "not exceeding 14 days, with results recorded on Form 5.\n"
        "- Working platforms must be properly decked, with guard-rails about 900–1150 mm high and "
        "adequate toe-boards.\n"
        "- Provide adequate access/egress and fall protection for scaffolders working at height.\n"
        "- Materials and components must be handled, lifted, stored, stacked and transported safely.\n"
        "- Competent persons and workers must have the training and experience defined in the Code.\n"
        "- Method statements and supervision must ensure scaffold stability, safe loading, and "
        "protection of workers and the public.\n\n"
        "Question rules:\n"
        "- Use only facts consistent with these references. Do NOT invent different dimensions or "
        "legal requirements.\n"
        "- Do NOT copy wording from official CIC test papers.\n"
        "- Focus on practical Hong Kong metal scaffolding safety.\n"
        "- Each question must have exactly 4 options and exactly 1 correct answer.\n"
        "- Output ONLY a JSON array with this schema:\n"
        "[{\n"
        '  \"id\": \"string\",\n'
        '  \"topic\": \"one_of_predefined_tags\",  # '
        + ", ".join(TOPIC_TAGS)
        + ", or \"unknown\"\n"
        '  \"question\": \"string\",\n'
        '  \"options\": [\"A\", \"B\", \"C\", \"D\"],\n'
        '  \"correct_index\": 0,\n'
        '  \"difficulty\": \"easy\" | \"medium\" | \"hard\"\n'
        "}]\n"
    )


def generate_question_bank(num_questions: int = 60) -> List[Dict[str, Any]]:
    system_prompt = _build_system_prompt()

    user_prompt = f"""
Generate {num_questions} multiple-choice questions for the Metal Scaffolder
Intermediate Trade Test written examination.

Requirements:
- At least half of the questions must directly test the 20 key memorisation points
  listed in the CIC IML-SM-EN-02 study material.[web:126]
- The remaining questions should test understanding of the Code of Practice
  (inspections, guard-rails and toe-boards, stability, competent persons, method
  statements, safe handling/storage/lifting, weather precautions and public protection).[web:74][web:93]
- Distribute questions roughly evenly across these topic tags:

{TOPIC_TAGS}

Remember:
- Exactly 4 options per question.
- Exactly 1 correct answer per question.
- Output ONLY a JSON array using the required schema.
"""

    response = client.chat.completions.create(
        model=DEPLOYMENT,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )

    content = response.choices[0].message.content.strip()
    start = content.find("[")
    end = content.rfind("]")
    if start == -1 or end == -1:
        raise ValueError("Model response did not contain a JSON array")

    raw = json.loads(content[start : end + 1])

    questions: List[Dict[str, Any]] = []
    for q in raw:
        if (
            not isinstance(q.get("question"), str)
            or not isinstance(q.get("options"), list)
            or len(q["options"]) != 4
            or not isinstance(q.get("correct_index"), int)
        ):
            continue

        topic = q.get("topic") or "unknown"
        if topic not in TOPIC_TAGS:
            topic = "unknown"

        difficulty = q.get("difficulty") or "medium"

        questions.append(
            {
                "id": q.get("id") or f"q_{len(questions)}",
                "topic": topic,
                "question": q["question"],
                "options": q["options"],
                "correct_index": q["correct_index"],
                "difficulty": difficulty,
            }
        )

    if len(questions) < 20:
        raise ValueError("Not enough valid questions generated to form a 20-question paper")

    return questions


def sample_written_paper(
    bank: List[Dict[str, Any]],
    num_questions: int = 20,
) -> List[Dict[str, Any]]:
    if len(bank) <= num_questions:
        selected = bank[:num_questions]
    else:
        by_topic: Dict[str, List[Dict[str, Any]]] = {}
        for q in bank:
            by_topic.setdefault(q["topic"], []).append(q)

        selected: List[Dict[str, Any]] = []

        for topic in TOPIC_TAGS:
            topic_qs = by_topic.get(topic, [])
            if not topic_qs:
                continue
            take = min(2, len(topic_qs))
            selected.extend(random.sample(topic_qs, take))

        if len(selected) < num_questions:
            remaining = [q for q in bank if q not in selected]
            needed = min(num_questions - len(selected), len(remaining))
            selected.extend(random.sample(remaining, needed))

    for i, q in enumerate(selected, start=1):
        q["paper_index"] = i

    return selected
