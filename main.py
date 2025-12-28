from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import JSONResponse
from sqlalchemy import text

import traceback, logging, os, uvicorn, time
from dotenv import load_dotenv

# 테스트 / 평가 관련
from Test.vocabulary_assessment import VocabularyAssessment
from Test.reading_assessment import ReadingAssessment
from Test.data.database import SessionLocal, engine, init_db

# 게임 관련
from Game.sentence_puzzle_game import SentencePuzzleGame

# 라우터 관련
from app.routes.games import game_router
from app.routes.tests import test_router

load_dotenv()

app = FastAPI()
SECRET_KEY = os.getenv("SECRET_KEY")

# ✅ CORS 설정
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://your-frontend-domain.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET_KEY", "super-secret-key"),  # 랜덤 문자열로 교체
    max_age=900,  # 15분
)

# 라우터 통합
app.include_router(game_router, prefix="/games", tags=["games"])
app.include_router(test_router, prefix="/test", tags=["test"])
# 로깅
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def wait_for_db(max_retries=30, delay=2):
    """DB 연결 대기"""
    for i in range(max_retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✅ DB 연결 성공!")
            return True
        except Exception as e:
            print(f"⏳ DB 연결 대기 중... ({i + 1}/{max_retries})")
            time.sleep(delay)

    print("❌ DB 연결 실패!")
    raise Exception("Database connection failed")


def initialize_embeddings():
    """임베딩 초기화"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM voca_labels"))
            count = result.scalar()

            if count > 0:
                print(f"✅ 임베딩 데이터 존재 ({count}개). 초기화 스킵")
                return

        print("🔄 임베딩 데이터 생성 시작...")
        from Test.data.embed_vocabulary import main as embed_main
        embed_main()
        print("✅ 임베딩 데이터 생성 완료")

    except Exception as e:
        print(f"⚠️ 임베딩 초기화 중 오류 (무시하고 진행): {e}")


# ---------------------------------------------------
# 🚀 앱 시작 시 데이터 초기화
# ---------------------------------------------------
@app.on_event("startup")
async def startup_event():
    # 시작 시
    print("🚀 FastAPI 서버 시작 중...")

    # 1. DB 연결 대기
    wait_for_db()

    # 2. DB 초기화 (pgvector + 테이블 생성)
    init_db()

    # 3. 임베딩 초기화 (데이터가 없을 때만)
    initialize_embeddings()

    # 게임 초기화
    puzzle_game = SentencePuzzleGame(data_path="Game/data/pickle/processed_sentences.pkl")
    app.state.puzzle_game = puzzle_game

    print("게임 초기화 완료 (한 번만 실행됨)")
    print("서버 시작: 최소 데이터 로딩 중...")

    try:
        with SessionLocal() as db:
            print("어휘력 평가 시스템 초기화 중...")
            app.state.vocab = VocabularyAssessment(db_session=db)
            print("문해력 평가 시스템 초기화 중...")
            reading = ReadingAssessment()
            #  FastAPI 전역 state 저장
            app.state.reading = reading

    except Exception as e:
        print(f"초기화 실패: {e}")
        raise

# ---------------------------------------------------
#  전역 예외 핸들러
# ---------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    error_trace = traceback.format_exc()
    logger.exception("Unhandled error occurred")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "trace": error_trace},
    )

# ---------------------------------------------------
# 실행 진입점
# ---------------------------------------------------
if __name__ == "__main__":
    use_https = os.getenv("USE_HTTPS", "false").lower() == "true"
    if use_https:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            ssl_keyfile="key.pem",
            ssl_certfile="cert.pem"
        )
    else:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True
        )
