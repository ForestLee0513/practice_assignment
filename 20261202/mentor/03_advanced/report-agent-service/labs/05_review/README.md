# 실습 05. Code Review & Error Handling
강의 38페이지 실습 안내 · 15분 · 03_advanced

## 학습 과제
21개 전체 Fixture 및 추가 사례에서 중첩 누락·큰 정수·XSS·Body 실패·HTML 오류·중복 제출을 확인. 최소 수정 및 정상 회귀 검증.

## 진행 순서
1. `git diff` 또는 `docs/base_main.txt`와 현재 main.py를 비교. `python -m tools.check_changes` 실행. 보호 파일이 변했다면 변경을 승인하지 말고 백업에서 복구.
2. 실제 8000 서버를 Ctrl+C로 종료한 뒤 `python -m tools.fixture_server`로 별도 테스트 서버 실행. /__cases에서 사례 선택 후 정확한 가상 질문과 Category 전체로 전송. 이전 정상 화면 다음 오류 사례도 시험.
3. `prompts/fix.md`에 재현 조건·기대·실제·오류 위치·허용 수정 범위를 채우고 AI에게 최소 수정 요청. 실패를 실제 LLM으로 반복 재현하지 않는다.
4. `python -m tools.run_lab 05` 및 같은 Fixture 재시험. review.md와 `outputs/review.md`에 변경 전후 검증 결과를 기록. 자동 검사는 학생 UI의 DOM/오류 표시를 자동 채점하지 않는다.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
소스 Diff와 에러 상태를 함께 보여준다. 실패 원인만 고치는 Prompt를 시연한다.
