from fastapi import APIRouter

from app.routes.tests import reading, vocabulary

test_router = APIRouter()
test_router.include_router(reading.router, prefix="/reading", tags=["reading"])
test_router.include_router(vocabulary.router, prefix="/vocabulary", tags=["vocabulary"])
