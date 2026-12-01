# 실습 06. Agent Result Visualization
강의 44페이지 실습 안내 · 15분 · 03_advanced

## 학습 과제
seq/compound·badshape/bigint/xss 및 선행 ID/Call ID를 대조. 표시 필드의 구조 검사와 서버 검증을 구분.

## 진행 순서
1. 실제 8000 서버가 종료됐는지 확인한다. 별도 Fixture 서버에서 `docs/fixture_guide.md`의 업무 사례 선택. 실제 응답 필드와 UI의 답변/출처/Trace/Tool Results/상태/검증 값 비교.
2. count의 MEETING 0, category_count의 RESEARCH_PLAN 선택 및 요청값, falseflag의 embedding_fresh=false, truncated의 3,000자 Preview 표시 확인. partial에서는 실제 SQL 부분 결과만 표시하고 완료로 바꾸지 않음.
3. 잘못된 데이터는 오류 상태로 표시하고 HTML 문자열은 실행하지 않는지 검토. 필요한 부분만 AI에게 수정 요청.
4. `python -m tools.run_lab 06`; `outputs/ui_results.md`에 각 사례의 JSON 필드와 표시 결과 기록. 자동 검사는 Fixture 데이터/전송 계약 검사이며 학생 UI 검증은 직접 한다.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
app.js renderSources/Trace/ToolResults를 열어 실제 JSON 필드를 가리킨다.
