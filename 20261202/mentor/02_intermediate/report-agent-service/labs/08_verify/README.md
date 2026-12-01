# 실습 08. Final Verification & Delivery
강의 56페이지 실습 안내 · 15분 · 02_intermediate

## 학습 과제
7개 업무와 실패/부분 완료 Fixture 검증 결과를 정리하고 Acceptance Checklist 완성.

## 진행 순서
1. 7개 업무(T01~T07) 중 아직 수행하지 않은 것만 실제 Browser에서 수행. 기존 캡처는 같은 UI 버전과 Task 조건일 때만 재사용 가능. 각 새 캡처를 `python -m tools.record_capture Txx`(실제 ID, 예: T03)로 등록한다. UI 파일 변경 후에는 영향을 받는 업무를 재시험하며, 자동 검사는 보수적으로 모든 이전 버전의 캡처를 거절한다. `outputs/live/T01.json` ~ `T07.json`을 실제 Response JSON으로 보관.
2. `python -m tools.run_lab 08 --live --allow-paid-llm` 실행 (전체 pytest, 모든 실제 캡처의 DB 계약, Direct RAG 1회 추가, 422 및 DB Snapshot). 누락/skip/불일치가 있으면 실패 또는 미완료. Snapshot 차이는 다른 사용자 변경 여부도 확인.
3. `prompts/acceptance.md`를 `outputs/acceptance.md`로 복사하고 실제 증거를 채운다. `outputs/verification.md`에 실행 결과와 미검증 항목을 기록.
4. 제출 전 .env/실제 본문/키/로그 제거. 소스·요구사항·Architecture·AI 수정 과정·민감정보를 제거한 결과 요약만 제출. Fixture 통과와 실제 서비스 완료를 구분.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
참조 UI 검사 결과와 Live 결과를 구분. 누락/skip은 미검증으로 남긴다.
