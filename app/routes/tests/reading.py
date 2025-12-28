# backend/routers/read.py (DB 제거)
import warnings, threading
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from Test.reading_assessment import ReadingAssessment

warnings.filterwarnings("ignore", category=FutureWarning, module="torch.nn.utils.weight_norm")

_READING_ASSESSMENT_INSTANCE = None

def set_reading_assessment(instance):
    global _READING_ASSESSMENT_INSTANCE
    _READING_ASSESSMENT_INSTANCE = instance

router = APIRouter()

# ---------------------------
# 🔹 요청/응답 스키마 정의
# ---------------------------
class ReadRequest(BaseModel):
    age_level: int | None = None
    max_count: int = 10
    mode: str = "qna"  # "qna", "comprehension", "auto"

class QuestionData(BaseModel):
    question_id: int
    paragraph: str
    question: str
    choices: list[str]
    correct_answer: str
    correct_index: int
    age_level: int

class ReadResponse(BaseModel):
    mode: str
    questions: list[QuestionData]
    error: str | None = None

class GameStartResponse(BaseModel):
    total_questions: int
    questions: list[QuestionData]

# ---------------------------
# 🔹 통합 엔드포인트
# ---------------------------
@router.post("/generate", response_model=ReadResponse)
def generate_reading_question(request: ReadRequest):
    """
    문단을 입력받아 QnA 또는 문해력 문제를 생성합니다.
    mode:
      - 'qna': T5 LoRA 기반 질문/정답 생성
      - 'comprehension': 형태소 기반 문해력 문제 생성
      - 'auto': 두 결과를 모두 반환
    """
    assessment = ReadingAssessment()
    questions = []

    for i in range(request.max_count):
        paragraph, difficulty = assessment.generate_random_paragraphs(1)[0]
        qna_result = assessment.generate_qna_from_paragraph(age=difficulty, paragraph=paragraph)
        q = assessment.create_question_from_qna(paragraph, qna_result, age_level=difficulty)

        questions.append(QuestionData(
            question_id=i + 1,
            paragraph=q['context'],
            question=q['question'],
            choices=q['choices'],
            correct_answer=q['correct_answer'],
            correct_index=q['correct_index'],
            age_level=q['age_level']
        ))

    return ReadResponse(
        mode=request.mode,
        questions=questions
    )