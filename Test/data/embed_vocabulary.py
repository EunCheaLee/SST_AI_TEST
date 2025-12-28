# Test/data/embed_vocabulary.py
import os
import pandas as pd
from sentence_transformers import SentenceTransformer
from sqlalchemy import text
from tqdm import tqdm

from Test.data.database import SessionLocal, engine


def check_data_exists():
    """데이터 존재 여부 확인"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM voca_labels"))
            count = result.scalar()
            print(f"📊 현재 voca_labels 레코드 수: {count}")
            return count > 0
    except Exception as e:
        print(f"❌ 데이터 확인 실패: {e}")
        return False


def main():
    """임베딩 생성 및 DB 저장"""

    # 이미 데이터가 있으면 스킵
    if check_data_exists():
        print("✅ 데이터가 이미 존재합니다. 임베딩 생성 스킵")
        return

    print("🔄 임베딩 생성 시작...")

    # SentenceTransformer 모델 로드
    model = SentenceTransformer('BM-K/KoSimCSE-roberta-multitask')

    # CSV 파일 읽기
    csv_path = os.path.join(os.path.dirname(__file__), "vocabulary_with_age.csv")
    df = pd.read_csv(csv_path)

    print(f"📄 총 {len(df)}개 단어 로드")

    # DB 세션 생성
    session = SessionLocal()

    try:
        # 데이터 삽입
        for _, row in tqdm(df.iterrows(), total=len(df), desc="Embedding words"):
            word = row['어휘']
            pos = row['품사']
            meaning = row['의미']
            field = row['분야']
            difficulty = row['difficulty_score']
            assigned_age = row['assigned_age']

            # 임베딩 생성: "단어: 의미" 형태로 인코딩
            embedding = model.encode(f"{word}: {meaning}").tolist()

            # Vector 형식으로 변환 ('[1.2, 3.4, ...]' 형태)
            embedding_str = '[' + ','.join(map(str, embedding)) + ']'

            # DB에 삽입 (중복 시 무시)
            session.execute(text("""
                INSERT INTO voca_labels (word, pos, meaning, field, difficulty, assigned_age, embedding)
                VALUES (:word, :pos, :meaning, :field, :difficulty, :assigned_age, :embedding::vector)
                ON CONFLICT (word) DO NOTHING
            """), {
                'word': word,
                'pos': pos,
                'meaning': meaning,
                'field': field,
                'difficulty': difficulty,
                'assigned_age': assigned_age,
                'embedding': embedding_str
            })

        # 커밋
        session.commit()
        print(f"✅ {len(df)}개 단어 임베딩 저장 완료!")

    except Exception as e:
        session.rollback()
        print(f"❌ 임베딩 저장 실패: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()