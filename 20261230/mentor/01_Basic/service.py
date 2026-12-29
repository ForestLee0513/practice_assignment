"""단독 실행은 python -m uvicorn service:app --port 8010 입니다."""
from lab import Need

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
        # 해설 20261230-B-07-02 · 프로세스 시작 시 모델 준비하기 [필수]
        # 라우터의 수명 주기 안입니다. Core 인스턴스 하나를 만들어 runtime.core에 보관하세요.
        # 요청마다 생성하지 않습니다. 준비가 끝난 뒤 GET /ai-core/health가 200인지 확인하세요.
        # yield 이전은 서비스 시작 시 실행됩니다. 한 워커 안에서 요청이 같은 모델을 공유합니다.
        # 실패하면 준비 상태가 None으로 남고 ready가 503을 보냅니다. 종료할 때 finally가 참조를 놓습니다.
        # BEGIN 20261230-B-07-02
        runtime.core = Core()
        # END 20261230-B-07-02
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
        # 해설 20261230-B-07-03 · 예측 API에서 추론 위임하기 [필수]
        # req는 요청 형식 검사를 통과한 객체입니다. ready로 준비된 Core를 얻어 공통 추론 함수를 호출하세요.
        # 결과 사전을 그대로 반환합니다. 표·사진·전력은 200, 잘못된 입력은 422, 모델 미준비는 503입니다.
        # 라우터는 HTTP 경계를 맡고 실제 추론은 Core.invoke에 모읍니다. 입력 형식 검증과 추론 중의 값 오류는 서로 다른 위치에서 처리됩니다.
        # BEGIN 20261230-B-07-03
        return ready().invoke(req)
        # END 20261230-B-07-03
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


app = FastAPI(title="Day 08 · AI Core")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def bad_input(request, exc):
    # 검증 오류에 사진 원문을 포함하지 않습니다.
    return JSONResponse(status_code=422, content={"errors":[
        {"field":list(e["loc"]), "message":e["msg"]} for e in exc.errors()]})
