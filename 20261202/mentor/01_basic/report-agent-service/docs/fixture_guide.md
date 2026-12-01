# Fixture 사례별 기대 결과
`python -m tools.fixture_server` → http://127.0.0.1:8010/__cases. 강의 43·49p의 21개 원본 + 추가 선택 3개. 질문을 정확히 복사하고 지정 Category(기본 전체/null). 별도 서버이며 실제 AI 호출 없음. 각 선택 후 UI에서 전송하고 /__last를 확인한다.
| ID | 기대 화면 | 검증 기준 |
|---|---|---|
| rag | 의미 검색 | HTTP 200 · completed · 실제 필드와 UI 일치 |
| status | 상태 조회 | HTTP 200 · completed · 실제 필드와 UI 일치 |
| title | 제목 검색 | HTTP 200 · completed · 실제 필드와 UI 일치 |
| detail | 상세 조회 | HTTP 200 · completed · 실제 필드와 UI 일치 |
| count | 건수 집계 | 유형별 rows, MEETING=0 유지 |
| seq | 제목 → 상세 | 검색 첫 ID와 상세 ID 일치, Trace 순서 |
| compound | 내용 + 상태 | RAG 출처와 실제 상태 조회 결과 모두 표시 |
| empty | 검색 결과 없음 | 근거 부족, 검색 결과 없음 |
| reject | 업무 미완료 | 미완료, 정상 완료 표시 금지 |
| partial | 부분 결과 있음 | 미완료 및 실제 SQL 부분 결과 유지 |
| invalid | 입력 오류 · 422 | HTTP 422 · 오류 · 실제 필드와 UI 일치 |
| timeout | LLM Timeout · 504 | HTTP 504 · 오류 · 실제 필드와 UI 일치 |
| network | 네트워크 오류 | HTTP 응답 없음; 오류 표시·입력 복구 |
| badjson | JSON 아님 | HTTP 200이나 JSON 아님; 완료 차단 |
| db503 | DB 오류 · 503 | HTTP 503 · 오류 · 실제 필드와 UI 일치 |
| citation500 | 출처 검증 오류 · 500 | HTTP 500 · 오류 · 실제 필드와 UI 일치 |
| xss | 본문의 HTML 문자 · 안전 표시 | HTML 문자열 그대로 표시, 실행 금지 |
| bigint | 안전 정수 범위 초과 | 안전 정수 범위 초과; 완료 차단 |
| badshape | JSON 구조 오류 · 집계 필드 누락 | 필수 집계 필드 누락; 완료 차단 |
| bodyfail | 응답 Body 읽기 실패 | HTTP 200 후 Body 읽기 실패; 완료 차단 |
| httphtml | HTTP 503 · HTML 오류 Body | HTTP 503 및 HTML Body; HTTP 상태 보존 |
| falseflag | 선택 · false 표시 | false 및 pending 표시 |
| truncated | 선택 · 3,000자 Preview 잘림 | 3,000자 Preview / 잘림 표시 |
| category_count | 선택 · RESEARCH_PLAN | Category를 RESEARCH_PLAN으로 선택; /__last payload_matches=true, 해당 유형 1행만 표시 |

Fixture를 실행하기 전에 실제 8000 서버를 종료한다. Network의 Request URL이 현재 Fixture Origin(8010)인지 확인한다. AI 생성 코드의 외부 URL/스크립트·자동 호출 여부를 먼저 검토한다. Fixture 서버는 임의 JS의 모든 네트워크 요청을 차단하는 Sandbox가 아니다.
