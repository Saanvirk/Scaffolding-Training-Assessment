from typing import List, Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from llm_client import generate_question_bank, sample_written_paper


app = FastAPI()

# --- CORS so Vue dev server can call FastAPI ---

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Models shared with frontend ---


class Question(BaseModel):
    id: str
    topic: str
    question: str
    options: List[str]
    correct_index: int
    difficulty: str
    paper_index: int


class GeneratePaperRequest(BaseModel):
    competency: str | None = None


class GeneratePaperResponse(BaseModel):
    questions: List[Question]


class SubmitQuizRequest(BaseModel):
    answers: List[int]
    # optional so we never 422 if client forgets
    correct_indices: List[int] | None = None


class SubmitQuizResponse(BaseModel):
    score: int        # 0–100 percentage
    passed: bool


class PracticalScoreRequest(BaseModel):
    components: Dict[str, Any]
    time_taken: float
    violations: List[str]


class PracticalScoreResponse(BaseModel):
    score: int
    feedback: str


# --- Phase 2: 20-question written paper generation ---


@app.post("/generate-written-paper", response_model=GeneratePaperResponse)
def generate_written_paper(req: GeneratePaperRequest):
    """
    Generate a CIC-style 20-question written exam paper.[web:126][web:93]
    """
    bank = generate_question_bank(num_questions=60)
    paper = sample_written_paper(bank, num_questions=20)
    return {"questions": paper}


# --- Quiz scoring with real marking, with safe fallback ---


@app.post("/api/quiz/{competency}/submit", response_model=SubmitQuizResponse)
def submit_quiz(competency: str, body: SubmitQuizRequest):
    answers = body.answers
    correct_indices = body.correct_indices

    total = len(answers)
    if total == 0:
        return SubmitQuizResponse(score=0, passed=False)

    # If correct_indices missing or wrong length, fall back to “attempted” score
    if not correct_indices or len(correct_indices) != total:
        attempted = sum(1 for a in answers if a is not None and a >= 0)
        pct = int(round(100 * attempted / total))
        score = max(0, min(pct, 100))
        passed = score >= 60
        return SubmitQuizResponse(score=score, passed=passed)

    # Real marking path: compare each answer to correct_index
    correct_count = sum(1 for a, c in zip(answers, correct_indices) if a == c)
    pct = int(round(100 * correct_count / total))
    score = max(0, min(pct, 100))
    passed = score >= 60

    return SubmitQuizResponse(score=score, passed=passed)


# --- Practical game scoring (placeholder) ---


@app.post("/api/game/practical/score", response_model=PracticalScoreResponse)
def score_practical(body: PracticalScoreRequest):
    base_score = 100
    penalty = 10 * len(body.violations)
    score = max(0, base_score - penalty)

    feedback = (
        "Good job, but review the flagged violations to improve safety performance."
        if body.violations
        else "Excellent work. No violations detected."
    )

    return PracticalScoreResponse(score=score, feedback=feedback)


@app.get("/")
def root():
    return {"status": "ok", "service": "scaffolder-trainer-backend"}
