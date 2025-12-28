import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from Test.data.models import Base

# PostgreSQL 연결 설정

load_dotenv()
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_HOST = os.getenv("DB_HOST")

DATABASE_URL = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLAlchemy 엔진 생성
engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    try:
        # pgvector extension 활성화
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()
            print("✅ pgvector extension 활성화 완료")

        # 테이블 생성
        Base.metadata.create_all(bind=engine)
        print("✅ 테이블 생성 완료")

        return engine
    except Exception as e:
        print(f"❌ DB 초기화 실패: {e}")
        raise

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_words_from_db(db: Session) -> list[str]:
    """DB에서 단어 목록 가져오기"""
    try:
        result = db.execute(text("SELECT word FROM voca_labels WHERE LENGTH(word) >= 2"))
        words = [row[0] for row in result.fetchall()]
        return words
    except Exception as e:
        print(f"⚠️ DB 단어 로드 실패: {e}")
        return []

# 세션 생성
engine = init_db()
SessionLocal = sessionmaker(bind=engine)
