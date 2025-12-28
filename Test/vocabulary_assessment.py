import random, re, os, json
from kiwipiepy import Kiwi
from sqlalchemy.orm import Session
from sqlalchemy import text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
filepath = os.path.join(BASE_DIR, "data/labeled_fairytale.json")

class VocabularyAssessment:
    def __init__(self, db_session: Session = None):
        self.db = db_session
        self.kiwi = Kiwi()

    def load_json_file(self) -> list[dict]:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"⚠️ JSON 로드 실패 ({filepath}): {e}")
            return []

    def _extract_nouns_from_paragraph(self, paragraph: str) -> list[str]:
        result = self.kiwi.analyze(paragraph)
        nouns = [token.form for token in result[0][0] if token.tag in ['NNG', 'NNP'] and len(token.form) >= 2]
        return list(set(nouns))

    def _find_similar_words_from_db(self, correct_answer: str, limit: int = 10) -> list[str]:
        """DB에서 임베딩 유사도 기반으로 유사 단어 찾기"""
        if not self.db:
            return []

        try:
            # voca_labels 테이블 내에서 임베딩 유사도 계산
            query = text("""
                SELECT v2.word
                FROM voca_labels v1
                JOIN voca_labels v2 ON v1.word != v2.word
                WHERE v1.word = :correct_answer
                  AND (v1.embedding <=> v2.embedding) >= 0.5
                ORDER BY v1.embedding <=> v2.embedding DESC
                LIMIT :limit
            """)

            result = self.db.execute(
                query,
                {"correct_answer": correct_answer, "limit": limit}
            )

            return [row[0] for row in result.fetchall()]

        except Exception as e:
            print(f"⚠️ DB 유사도 검색 실패: {e}")
            return []

    # 🔹 후보 필터링 로직
    def _is_valid_distractor(self, word: str, answer: str) -> bool:
        word = word.strip()
        # 1️⃣ 길이 제한
        if len(word) < 2 or len(word) > 5:
            return False
        # 2️⃣ 정답과 부분적으로 2글자 이상 겹치면 제외
        for i in range(len(answer) - 1):
            sub = answer[i:i + 2]
            if sub in word:
                return False
        # 3️⃣ 한글 외 문자 포함 시 제외
        if not re.fullmatch(r"[가-힣]+", word):
            return False
        # 4️⃣ 정답과 동일하면 제외
        if word == answer:
            return False
        return True

    def _generate_distractors_from_list(
            self,
            correct_answer: str,
            candidate_words: list[str],
            max_count: int = 3
    ) -> list[str]:
        """후보 단어 리스트에서 오답 생성 (필터링 + 정렬)"""
        # 필터링
        filtered = [w for w in candidate_words if self._is_valid_distractor(w, correct_answer)]

        # 중복 제거
        filtered = list(dict.fromkeys(filtered))

        # 간단한 유사도 계산 (문자열 기반)
        def simple_similarity(word1, word2):
            return sum(a == b for a, b in zip(word1, word2)) / max(len(word1), len(word2))

        # 유사도 기반 정렬
        filtered.sort(key=lambda w: simple_similarity(w, correct_answer), reverse=True)

        return filtered[:max_count]

    def _generate_distractors(
            self,
            correct_answer: str,
            paragraph: str,
            age_level: int = 7
    ) -> list[str]:
        """오답 선택지 생성 (임베딩 유사도 기반)"""
        distractors = []

        # 1순위: DB 임베딩 유사도
        if self.db:
            similar_words = self._find_similar_words_from_db(correct_answer, limit=10)
            distractors.extend(self._generate_distractors_from_list(correct_answer, similar_words, 5))

        # 2순위: 같은 문단의 명사
        if len(distractors) < 3:
            paragraph_nouns = self._extract_nouns_from_paragraph(paragraph)
            remaining = self._generate_distractors_from_list(correct_answer, paragraph_nouns, 3)
            distractors.extend(remaining)

        # 3순위: DB에서 같은 난이도 랜덤
        if len(distractors) < 3 and self.db:
            try:
                query = text("""
                            SELECT word FROM voca_labels
                            WHERE assigned_age BETWEEN :min_age AND :max_age
                            AND word != :correct_answer
                            AND LENGTH(word) >= 2
                            ORDER BY RANDOM()
                            LIMIT 10
                        """)

                result = self.db.execute(
                    query,
                    {
                        "min_age": age_level - 1,
                        "max_age": age_level + 1,
                        "correct_answer": correct_answer
                    }
                )

                random_words = [row[0] for row in result.fetchall()]
                remaining = self._generate_distractors_from_list(correct_answer, random_words, 5)
                distractors.extend(remaining)

            except Exception as e:
                print(f"⚠️ DB 랜덤 검색 실패: {e}")

        # 최종 중복 제거
        distractors = list(dict.fromkeys(distractors))
        return distractors[:3]

    def generate_fill_in_blank_question(self, age_level: int) -> dict:
        data = self.load_json_file()
        candidate_sentences = [s["sentence"] for obj in data for s in obj.get("labeled_text", []) if s.get("difficulty") == age_level]
        if not candidate_sentences:
            candidate_sentences = [s["sentence"] for obj in data for s in obj.get("labeled_text", [])]
        if not candidate_sentences:
            return {"error": f"No sentences available for age_level={age_level}"}

        sentence = random.choice(candidate_sentences).strip()
        words = sentence.split()
        blank_idx = random.randint(0, len(words)-1)
        correct_word = words[blank_idx]
        words[blank_idx] = "_____"
        blank_sentence = " ".join(words)

        distractors = self._generate_distractors(correct_word, sentence, age_level)
        choices = distractors + [correct_word]
        random.shuffle(choices)

        return {
            "type": "fill_in_blank",
            "age_level": age_level,
            "sentence": sentence,
            "question": "다음 빈 칸에 알맞는 단어를 고르세요.",
            "blank_sentence": blank_sentence,
            "choices": choices,
            "correct_answer": correct_word,
            "correct_index": choices.index(correct_word)
        }

# 테스트
if __name__ == "__main__":
    assessment = VocabularyAssessment()
    q = assessment.generate_fill_in_blank_question(age_level=7)
    import json
    print(json.dumps(q, ensure_ascii=False, indent=4))
