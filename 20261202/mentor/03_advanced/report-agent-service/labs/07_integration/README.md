# 실습 07. End-to-End Integration & Debugging
강의 51페이지 실습 안내 · 25분 · 03_advanced

## 학습 과제
T01/T05/T06/T07의 Network/DOM/서버 로그 Request ID와 독립 SQL 결과 대조. 46~47p Sequence를 실제 기록으로 설명.

## 진행 순서
1. Fixture 서버 종료. `python -m tools.check_changes` 실행. 실제 FastAPI 서버 시작: `python -m app.main`, http://127.0.0.1:8000/ .
2. F12 Network를 켜고 `docs/tasks.md`의 T01/T05 (응용·심화 T06/T07 추가)를 실제 UI에서 전송. 정상 완료가 아니면 실패 기록 및 원인 확인. 이전 04에서 동일한 UI 버전·Task 조건의 정상 T05 증거가 있다면 재사용 가능.
3. 각 실제 JSON을 `outputs/live/T01.json` 등의 이름으로 저장. 각각 `python -m tools.record_capture T01`처럼 등록한다. ID/Keyword 변경 시 동일 옵션을 전달한다. 응답값과 UI/Network/로그의 Request ID 대조. LLM 요청마다 비용 발생 가능.
4. `python -m tools.run_lab 07 --live` (필요시 --report-id/--keyword/--missing-id). 독립 SQL 비교와 기존 API 테스트. 실제 Browser 화면 검증은 review.md에 기록.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
WORKFLOW_GUIDE와 app.js / API / Agent 주석을 따라 파일 간 호출과 실제 IO를 설명한다.
