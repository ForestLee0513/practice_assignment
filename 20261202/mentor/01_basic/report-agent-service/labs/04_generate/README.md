# 실습 04. AI Code Generation & Integration
강의 31페이지 실습 안내 · 20분 · 01_basic

## 학습 과제
AI가 3개 static 파일을 생성하도록 요청. 제공 main.py 최소 Patch 적용. Fixture count 확인 후 실제 T05 요청.

## 진행 순서
1. 승인된 `prompts/build.md` + `context.json` + `docs/MAIN_PATCH.md`로 AI에게 코드 생성을 요청. HTML/CSS/JS 세 파일만 작성하고 main.py 최소 Patch 적용. .env/outputs가 없는 복사본을 사용하고 허용 파일만 원래 프로젝트에 반영.
2. `python -m tools.check_changes`와 `python -m tools.run_lab 04` 실행. 기존 코드 수정/정적 경로 문제가 있으면 AI에게 최소 수정 요청. main.py의 AST 검사 형태는 제공 Patch 기준이다.
3. `python -m tools.fixture_server` → http://127.0.0.1:8010/__cases 에서 count 선택, 질문 복사 → 테스트 UI 전송. `/__last`의 payload_matches=true, calls=1 확인. 실제 API 호출 없음.
4. Fixture 종료. 서버 A `python -m app.main` → http://127.0.0.1:8000/. F12 Network 열고 실제 T05 전송(유료). `outputs/live/T05.json`에 실제 JSON 저장. Network와 화면을 대조하고 `python -m tools.record_capture T05`로 현재 UI 버전의 증거를 등록한다(예시 ID/Keyword를 변경했다면 동일 옵션 전달).
5. 터미널 B `python -m tools.run_lab 04 --live` (DB/API 검사, LLM 재호출 없음). UI 표시/Network 증거는 review.md에 직접 기록.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
참조 UI가 이미 포함됨. 학생과 같은 Fixture/API 단계로 시연하되 직접 생성 결과가 정답과 같을 필요는 없다.
