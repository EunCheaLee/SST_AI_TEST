# routes/sentence_puzzle.py (DB 제거)
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from Game.sentence_puzzle_game import SentencePuzzleGame

router = APIRouter(prefix="/puzzle", tags=["sentence_puzzle"])

# Request/Response Models
class GeneratePuzzleRequest(BaseModel):
    age: int

# 게임 인스턴스
game = SentencePuzzleGame()

@router.post("/generate")
def generate_puzzle(request: GeneratePuzzleRequest):
    """연령대에 맞는 문장 퍼즐을 생성"""
    try:
        puzzle = game.generate_puzzle(request.age)
        return puzzle
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))