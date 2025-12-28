from fastapi import APIRouter
from app.routes.games import sentence_puzzle

game_router=APIRouter()
game_router.include_router(sentence_puzzle.router)
