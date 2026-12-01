# Acceptance Checklist
결과를 PASS / FAIL / 미검증으로 기록하고 각 항목의 증거 경로를 적는다. Fixture와 Live를 구분한다.
| 항목 | 검증 기준 | 결과 | 증거 |
|---|---|---|---|
| C01 Architecture | Layer/Process/HTTP 경계 설명 | | |
| C02 변경 범위 | check_changes + main.py Diff + 승인 목록 | | |
| C03 기술 제약 | HTML CSS Vanilla JS, 외부 설치/CDN 없음 | | |
| C04 API | POST /api/v1/agent/ask + JSON, Category 전체 null | | |
| C05 상태 | completed/insufficient_evidence/incomplete 구분 | | |
| C06 결과 | answer/sources/trace/SQL/validation/request_id/latency 표시 | | |
| C07 안전 | 0/false 보존, XSS 문자열 텍스트, 안전 정수/중첩 구조 검사 | | |
| C08 실패 | HTTP/Network/Body/JSON 구분, 이전 결과 제거 | | |
| C09 Loading | 중복 제출 1건, 성공/실패 복구 | | |
| C10 Live | T01~T07 브라우저 요청·응답·DOM 대조 및 독립 SQL | | |
| C11 회귀 | Direct RAG·422·DB Snapshot | | |
| C12 보안 | Key·DB URL·민감 로그·원문 외부 전달 없음 | | |
