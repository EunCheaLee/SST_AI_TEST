# vocab.py (수정된 버전)
from typing import Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from Test.vocabulary_assessment import VocabularyAssessment
from Test.data.database import get_db

DEFAULT_VOCABULARY_AGE = 4

router = APIRouter()

# ---------------------------
# 🔹 Pydantic 모델
# ---------------------------
class QuestionRequest(BaseModel):
    age_level: Optional[int] = None
    max_count: int = 10  # ✅ 생성할 문제 개수

class QuestionData(BaseModel):
    question_id: int
    question: str
    blank_sentence: str
    choices: list[str]
    correct_answer: str
    correct_index: int
    age_level: int

class GameStartResponse(BaseModel):
    total_questions: int
    questions: list[QuestionData]

# ---------------------------
# 🔹 게임 시작 (문제 10개 미리 생성)
# ---------------------------
@router.post("/generate", response_model=GameStartResponse)
def generate_vocab_game(
    request: QuestionRequest,
    request_data: Request
):
    """
    어휘력 게임 시작: 10개 문제를 미리 생성

    Args:
        age_level: 난이도 (기본값: 4)
        num_questions: 생성할 문제 개수 (기본값: 10)

    Returns:
        GameStartResponse: 생성된 모든 문제 리스트
    """
    age_level = request.age_level or DEFAULT_VOCABULARY_AGE
    num_questions = request.max_count  # max_count 사용

    vocab_obj: VocabularyAssessment = request_data.app.state.vocab

    questions = []
    for idx in range(1, num_questions + 1):
        question_data = vocab_obj.generate_fill_in_blank_question(age_level=age_level)

        if "error" in question_data:
            raise HTTPException(status_code=500, detail=question_data["error"])

        questions.append(QuestionData(
            question_id=idx,
            question=question_data["question"],
            blank_sentence=question_data["blank_sentence"],
            choices=question_data["choices"],
            correct_answer=question_data["correct_answer"],
            correct_index=question_data["correct_index"],
            age_level=question_data["age_level"]
        ))

    return GameStartResponse(
        total_questions=len(questions),
        questions=questions
    )