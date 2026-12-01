# 요구사항 명세 — Day33
- HTML/CSS/Vanilla JavaScript만 사용. 외부 CDN, Framework, npm, 별도 Frontend 서버 금지.
- 신규 `app/static/index.html`, `styles.css`, `app.js`. `app/main.py` 정적 파일 제공만 수정. `docs/MAIN_PATCH.md`의 최소 Patch 준수. 기존 API·Backend·DB·requirements 변경 금지.
- 6종 Category + 전체(null), 질문 trim 후 5~1000자, 전송/Loading. POST `/api/v1/agent/ask`, JSON. 응답의 answer, sources, tool_trace, tool_results, status, validation, request_id, latency_ms 표시.
- SQL Tool 결과는 tool 이름별 data 구조로 표시: status의 index_status/revision/embedding_fresh, title의 rows(최대 5건), detail의 row/content_preview/truncated(최대 3000자), count의 rows(0 포함). RAG는 answer/sources/trace.
- completed/insufficient_evidence/incomplete를 구분, 부분 결과 표시. HTTP·Network·Body·JSON·응답 구조 실패 구분; 잘못된 정수 표시 금지. Loading 중 중복 제출 방지, 이전 결과 제거, 성공/실패 후 입력 복구.
- textContent/createElement 등 안전한 출력. .env/키/DB URL/실제 원문/민감 로그 노출·자동 재시도·Fixture fallback 금지. 현재 UI의 중복 제출 방지일 뿐 서버 Idempotency/취소/전체 Deadline이 아님.
- 기존 Agent/Direct RAG API 정상 유지. 단계별 테스트, 수동 DevTools, 실제 Browser 7개 업무, 독립 SQL 대조, DB Snapshot 검증. 실제 실행하지 않은 경우 미검증.
