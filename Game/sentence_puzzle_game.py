# game/sentence_puzzle_game.py (DB 제거)
from typing import Dict, Any
from Game.train_embedding import FairytalePuzzleGenerator
import uuid

class SentencePuzzleGame:
    def __init__(self, data_path: str = 'Game/data/pickle/processed_sentences.pkl'):
        self.puzzle_generator = FairytalePuzzleGenerator(data_path=data_path)

    def generate_puzzle(self, age: int) -> Dict[str, Any]:
        """퍼즐 생성"""
        puzzle = self.puzzle_generator.generate_puzzle(age=age)
        if not puzzle:
            raise Exception("해당 조건에 맞는 퍼즐을 생성할 수 없습니다")

        puzzle_id = str(uuid.uuid4())

        return {
            "puzzle_id": puzzle_id,
            "age": age,
            "title": puzzle["title"],
            "pieces": puzzle["pieces"],
            "word_count": puzzle["word_count"],
            "metadata": puzzle.get("metadata", {}),
            "original_sentence": puzzle["original_sentence"]
        }