# WORKFLOW GUIDE — 전체 연동 설명
## 1. 실행 위치와 책임 (5~7p)
Browser는 HTML/CSS/JS를 실행한다. Python/Uvicorn이 HTTP 요청을 받아 FastAPI Router로 전달한다. Runtime은 프로세스 단위로 재사용되며 DB는 별도 PostgreSQL 프로세스, GPU는 로컬 추론 자원, Chat Model은 외부 API다. Layer는 논리적 책임 분리이며 모든 요청이 같은 경로를 거치는 것은 아니다.
```
Browser (Presentation) --HTTP--> FastAPI (API + Pydantic)
                                  |-- Runtime (Application)
                                  |-- AgentService / RagService (Service)
                                      |-- Tool / RAG (AI Core)
                                      |-- Repository --SQL--> PostgreSQL
                                      |-- Embedding/Reranker --> CUDA
                                      |-- Chat Model --HTTPS--> LLM API
```
## 2. 최초 화면 로드 (25~27p)
`python -m app.main` → create_app() → Router 등록 / GET /, mount /static → Browser GET / → FileResponse(index.html) → Browser가 CSS/JS 별도 GET → defer된 JS가 DOM과 이벤트를 연결. 이 과정 자체에는 모델 호출이 없다. 상대 URL은 같은 Origin을 호출한다. 별도 포트 배포/CORS/Reverse Proxy/SSE/WebSocket은 비교 개념으로 구현하지 않는다.
## 3. 전송 버튼부터 답변까지 (29~30, 45~47p)
| 순서 | 파일/함수 | 입력 → 출력 및 연결 |
|---|---|---|
| 1 | index.html / app.js submit | 질문, Category → JS 객체. preventDefault로 페이지 이동 방지, pending으로 같은 화면 잠금 |
| 2 | app.js / fetchAgent | JSON.stringify(payload) → POST /api/v1/agent/ask, 상대 경로 |
| 3 | api/agent.py / ask | AskRequest 검증 → ID 검사 → Runtime.health → Request ID/Meter → AgentService.ask |
| 4 | agent.py / ask | TaskSpec/RequestScope → create_agent에 5개 Tool 등록. 모델이 호출을 제안하고 서버가 Tool 인수/업무 범위를 확인해 실행 |
| 5 | tools/*.py | RAG는 RagService.run → Retriever/GPU E5 → Repository/pgvector → Reranker → Context/LCEL/LLM. SQL 4종은 Repository의 고정 SQL/바인딩. 결과를 ToolMessage/Ledger로 전달 |
| 6 | agent.py / measure_model | 앞선 ToolMessage와 Ledger 대조 후 다음 모델 판단. T06에서는 제목 결과가 모델에 반환된 뒤 상세 조회 허용. 독립 복합 업무 순서는 고정하지 않음 |
| 7 | services/validator.py / finalize | 실제 Tool 결과/인수/업무 완료/Citation 검증 → AskResponse. SQL 값은 서버의 실제 데이터로 구성 |
| 8 | api/agent.py → app.js | JSON Response 수신. HTTP Status와 Body 읽기/JSON Parsing/표시 계약 구분. HTTP 200도 업무 미완료일 수 있음 |
| 9 | app.js / renderResult | answer/sources/trace/tool_results/meta를 안전한 텍스트와 Table로 표시. 0/false 보존. SQL 결과에서 RAG 출처를 만들지 않음 |
| 10 | app.js / finally | 성공/실패 모두 입력 복구. 실패 시 이전 결과 제거. Browser 시간과 서버 Meter 측정 범위 다름 |
## 4. 호출 흐름의 차이
- T01: Agent의 LLM 판단 → rag_search 내부 GPU·DB·RAG 생성 모델 → ToolMessage → Agent 모델 → Validator. RAG 내부 모델과 Agent 모델 호출은 동일 요청 Meter를 공유하지만 별도 호출이다.
- T06: Agent Model → 제목 조회 → 결과 메시지 첫 ID → 다음 모델 판단 → 상세 조회 → 결과 검증. 같은 Model batch에서 상세 조회를 미리 제안하면 허용되지 않는다.
- T05: SQL 집계 자체는 GPU·LLM 필요 없음. Agent 판단은 실제 LLM을 사용한다. 공통 health는 기존 준비 상태 확인 정책을 유지한다.
## 5. 실패 경계
422 입력, 503 DB/GPU/LLM 등 구체 코드 확인, 504 LLM Timeout, 500 출력/Tool 계약 오류. HTTP 응답 없는 실패·Body 읽기·JSON 형식 오류 구분. UI 검사와 Backend 계약/사실성 검증은 역할이 다르다. 요청별 독립 실행이며 서버 Memory/Streaming/인증·인가/전체 Deadline은 구현하지 않는다.

## 검증과 연동 (강의 53~56p)
Browser Network의 실제 POST 응답 → `outputs/live/Txx.json` → `tools.record_capture`로 같은 UI 버전 기록 → `tools.live_check`의 실제 DB/계약 대조. Fixture 서버는 별도 8010이며 8000 종료 후 사용한다. 학생 UI는 함수명/DOM을 참조 코드와 일치시킬 필요가 없다.
