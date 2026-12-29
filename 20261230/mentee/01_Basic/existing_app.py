"""수업용 기존 서비스의 사본입니다. 실제 업무 프로젝트를 수정할 필요가 없습니다."""
from fastapi import FastAPI
from service import router

app=FastAPI(title="기존 보고서 서비스 + AI Core")

@app.get("/reports/{report_id}")
def get_report(report_id:int):
    return {"id":report_id,"title":"전력 수요 보고서"}

# 기존 app을 다시 만들지 않고 도메인 라우터를 한 번만 등록합니다.
app.include_router(router)
