"""단독 실행은 python -m uvicorn service:app --port 8010 입니다."""
from contextlib import asynccontextmanager
import logging
from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from ai_core import Core, Request


class Runtime:
    core = None


runtime = Runtime()


@asynccontextmanager
async def lifespan(app):
    # 시작할 때 한 번 로드하고, 파일이 잘못됐을 때도 준비 실패를 조회하게 합니다.
    try:
        runtime.core = Core()
    except Exception:
        runtime.core = None
        logging.exception("설정, 파일, 모델 구조를 점검하세요.")
    try:
        yield
    finally:
        runtime.core = None


router = APIRouter(prefix="/ai-core", lifespan=lifespan)


def ready():
    if runtime.core is None:
        raise HTTPException(503, "모델이 준비되지 않았습니다.")
    return runtime.core


@router.get("/health")
def health():
    ready()
    return {"ready": True}


@router.get("/model-info")
def info():
    return ready().info()


@router.post("/predict")
def predict(req: Request):
    try:
        return ready().invoke(req)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


app = FastAPI(title="Day 08 · AI Core")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def bad_input(request, exc):
    # 검증 오류에 사진 원문을 포함하지 않습니다.
    return JSONResponse(status_code=422, content={"errors":[
        {"field":list(e["loc"]), "message":e["msg"]} for e in exc.errors()]})
