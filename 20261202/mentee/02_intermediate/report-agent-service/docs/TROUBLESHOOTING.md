# Troubleshooting
| 문제 | 확인할 위치 | 조치 |
|---|---|---|
| 압축 경로 너무 김 | Windows 파일 탐색기 | C:/workspace 등 짧은 경로에 해제 |
| 첫 01에서 /가 404 | 수강생 UI는 아직 없음 | /docs로 확인 |
| /static 404 | main.py mount 및 세 파일 | MAIN_PATCH.md대로 구성 후 서버 재시작 |
| 화면 클릭 무반응 | DevTools Console | 이벤트·DOM ID·defer 확인 |
| 요청 없음 | Network | 상대 URL, POST, JSON 확인 |
| 422 | Request Schema | question 5~1000자, 전체 null, ID/지원 표현 |
| 503 | error.code | DB/CUDA/LLM 설정에 따라 진단; CPU fallback 없음 |
| 504 | LLM_TIMEOUT | 실제 인증/모델 확인, 개별 Timeout과 전체 Deadline 구분 |
| HTTP 200 미완료 | status/Trace/results | 필요한 Tool 실행 여부 확인 |
| Fixture 422 | /__last | 해당 사례 질문과 Category 전체로 정확하게 입력 |
| check_changes 실패 | 보호 파일 및 main.py | base_main.txt와 비교, 승인되지 않은 수정 복구 |
| DB Snapshot 불일치 | 동시 데이터 변경 | 다른 사용자 변경 여부 확인, 새 기준 프로젝트에서 재시험 |
| pytest skip | SDK 환경 | pip check 및 SDK import, skip은 미검증 |
| capture_ui_changed / capture_modified | UI 버전·JSON Hash | 실제 Network·DOM을 다시 확인하고 새 응답 저장 후 record_capture 실행 |
| server_ui_version_mismatch | 8000 서버의 정적 파일 | 다른 프로젝트 서버를 종료하고 현재 프로젝트에서 재시작, 브라우저 새로고침 |


## D33 테스트 오류 진단 (추가)

기존 명령을 그대로 사용합니다. 예: `python -m tools.run_lab 01 --live --allow-paid-llm`.

- 테스트 터미널: `[D33-01]`은 보호 파일/Fixture, `[Live]`는 실제 실행 단계입니다. 실패한 `phase`, `case`, `endpoint`, `required_tools`, `exception_type`, `location`(파일/줄/함수), `hint`를 확인하세요. Fixture 실패/skip이면 `test_issues`와 pytest 원래 출력을 확인합니다. 성공 기준과 exit code는 기존과 같습니다.
- `outputs/lab_XX_checks.json` 및 `outputs/lab_XX_live.json`: 이전 결과에 안전한 진단 메타데이터가 추가됩니다. 실패한 테스트에서 이미 서버가 보낸 오류는 `error.code`와 `error.details.reason`을 확인하세요. `diagnostic.http.actual`은 실제 HTTP 상태이고, `expected`는 검사에서 기대한 상태입니다.
- 서버 터미널(`python -m app.main`): `D33 HTTP 오류` 로그에서 실제 서버 코드 위치와 오류 이유를 확인합니다. 클라이언트의 `location`은 로컬 검증 위치이지 원격 서버의 소스 위치가 아닙니다. 422 의도적 회귀 검사는 오류 로그가 출력되어도 기대한 HTTP 422이면 통과입니다.
- `agent_citation`, `rag_citation`, `rag_status_rule`: 서버 로그 `observed`의 `model_status`, `inline_count`, `declared_count`, `allowed_count`, `inline_matches_declared`, `declared_subset_of_allowed`, `duplicate_free`, `source_id_format_valid`를 확인합니다. 이 값은 원문 없이 출처 계약을 설명합니다. `rag_status_rule`이 RagService에서 발생하면 해당 위치의 found/not_found 규칙을 확인합니다.
- HTTP 200이지만 업무 미완료: `response.status`, `validation`, `tool_trace`, `required_tools_not_found`를 확인합니다. Tool Trace는 확인된 실행 요약이며 모델의 모든 호출 시도를 뜻하지 않습니다.
- `invalid_model_json`: `content_type`, `cause_type`, `validation_fields`를 확인합니다. 입력값/원본 JSON/보고서 본문/API 키는 진단에 추가하지 않습니다. 기존 `outputs`의 정상 실행 응답 자체에는 실제 보고서 데이터가 저장될 수 있으니 외부 공유하지 마세요.
- 캡처 관련 실패는 `case`의 `outputs/live/Txx.json` 및 `Txx.meta.json`, 해당 UI 버전과 `record_capture` 결과를 확인합니다.

프롬프트·Tool 구현·완료/출처 검증·HTTP 응답 계약은 변경하지 않았습니다. 서버를 재시작한 후 테스트하세요. 수강생이 `docs/base_hash.json`을 직접 바꿔 검사 우회하지 않습니다.
