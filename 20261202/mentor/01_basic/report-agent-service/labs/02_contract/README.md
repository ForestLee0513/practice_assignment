# 실습 02. API Contract & Communication
강의 17페이지 실습 안내 · 10분 · 01_basic

## 학습 과제
Swagger UI에서 URL/POST, question/category_code, answer와 status를 확인.

## 진행 순서
1. 01에서 서버를 종료했다면 `python -m app.main`으로 다시 시작하고 http://127.0.0.1:8000/docs 를 연다. `/docs` 및 `app/schemas/agent.py`, `app/schemas/rag.py`에서 실제 계약 확인. `prompts/context.json`은 실제 모델에서 추출한 Schema와 가상 응답이다.
2. `python -m tools.run_lab 02` 실행. 테스트는 가상 JSON과 실제 Pydantic 계약 대조이며 LLM을 호출하지 않는다.
3. `outputs/api_contract.md`에 URL/Method/Header/Body, 200 업무 상태, 422·503·504 구분, `tool_results`와 `sources` 차이를 작성. 실제 원문이나 키를 첨부하지 않는다. 확인이 끝나면 서버를 Ctrl+C로 종료한다.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
Context는 가상 데이터만 제공. SQL tool_results와 RAG sources를 분리하여 설명한다.
