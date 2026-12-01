# ① 구현 계획 요청

[계획 요청] 아직 파일을 수정하거나 Terminal 명령을 실행하지 마라. 제공한 API 계약 및 프로젝트 파일 구조를 기준으로, 최소 UI 구성·허용 변경 파일·요청/응답 연결·실패 처리·검증 방법을 제안하라. 불확실한 계약은 추측하지 말고 확인이 필요한 항목으로 표시하라. .env·실제 원문·민감한 로그는 읽거나 전송하지 마라.

현재 프로젝트는 FastAPI + LangChain 기반 기술보고서 AI Agent(report-agent-service)이다. 기존 Backend가 정상 작동한다고 가정하고, 별도로 제공한 API 계약과 가상 응답을 기준으로 작업하라.

[역할 및 변경 범위]
- HTML, CSS, Vanilla JavaScript만 사용해 간단한 단일 화면을 구현한다. React, Vue, Bootstrap, Tailwind, npm, Node.js, 외부 CDN, 별도 Frontend 서버는 사용하지 않는다.
- 신규 파일: app/static/index.html, app/static/styles.css, app/static/app.js.
- 수정 파일: app/main.py의 정적 파일 제공 관련 import와 create_app() 내부 GET / 및 /static mount만. 기존 Runtime, Lifespan, Router, 예외 처리, 모델 설정은 유지한다.
- 기존 app/api, app/agent.py, app/core, app/db, app/rag, app/schemas, app/services, app/tools, requirements.txt는 수정하지 않는다. 새로운 DB·재인덱싱·패키지 설치는 하지 않는다.
- 먼저 수정 계획과 변경 파일 목록을 제시한다. 승인 후 허용 범위만 수정한다. IDE 접근이 없으면 파일별 코드와 main.py 최소 변경안을 제시한다.

[UI 요구사항]
- 질문 입력(공백 제거 후 5~1,000자), 기존 6개 Category 선택(전체는 null), 전송 버튼.
- POST /api/v1/agent/ask로 Content-Type: application/json, JSON.stringify({question, category_code})를 보내고 실제 응답을 읽는다. /health와 /api/v1/rag/ask는 변경하지 않는다.
- answer, sources, tool_trace, tool_results, status, validation, request_id, latency_ms를 표시한다. 서버 Meter와 Browser 측정 시간을 혼동하지 않는다.
- SQL Tool 결과는 tool 이름에 따라 data를 처리한다. lookup_status의 상태, search_by_title의 rows(최대 5건), get_report_detail의 row와 3,000자 Preview/truncated, count_reports_by_category의 rows를 정확히 표시한다. rag_search는 answer/sources/trace로 표시한다. 0/false를 누락하지 않는다.
- HTTP 200의 completed, insufficient_evidence, incomplete를 구분한다. incomplete의 SQL 결과는 부분 결과로 표시한다. HTTP 오류, Network 실패, Body 읽기 및 JSON Parsing 오류를 구분한다. UI에 필요한 중첩 필드와 자료형, Number.isSafeInteger를 검사하고 잘못된 응답은 성공으로 표시하지 않는다.
- 처리 중 입력과 버튼을 잠그고 중복 제출을 막는다. 이전 결과를 지우고 성공/실패 모두 입력을 복구한다. 자동 재시도·전역 중복 방지·서버 취소를 구현했다고 주장하지 않는다.
- textContent/createElement 등 안전한 출력 사용. API Key, DB URL, 실제 원문 및 원본 오류를 UI나 로그에 넣지 않는다. 고정 가상 데이터를 실제 조회 결과로 표시하지 않는다. 프로젝트 루트가 아니라 app/static만 mount한다.

[검증]
- 생성 코드를 검토할 파일, 실행 명령(python -m app.main), http://127.0.0.1:8000/ 접속, DevTools Network 확인 방법과 정상·실패 테스트를 제시한다.
- 실제 API/LLM 호출, 설치, DB 변경, 파일 삭제는 자동 실행하지 않는다. 사람이 승인한 테스트에서만 실제 호출한다. 실패 재현은 Fixture 사용. 기존 Direct RAG API와 Agent 계약 회귀 확인.
- 실제 테스트하지 않은 항목은 미검증으로 표기한다. UI 생성만으로 업무 완료를 주장하지 않는다.

추가: main.py는 docs/MAIN_PATCH.md의 최소 Patch 형태 사용. 제공된 context.json과 가상 Fixture만 활용.
