# 실습 01. Backend Baseline & Architecture
강의 8페이지 실습 안내 · 10분 · 02_intermediate

## 학습 과제
Logical Architecture와 Deployment Architecture를 구분하고 Direct RAG와 Agent 응답을 비교.

## 진행 순서
1. AI Tool에 프로젝트를 열기 전, .env/outputs/민감 파일이 없는 복사본을 확보한다. 기존 CUDA venv를 활성화하고 `.env.example`을 참고해 로컬 `.env`를 설정한다.
2. `python -m tools.check_environment` 및 `python -m tools.check_report_db --report-id 63 --missing-id 999999` 실행. 적격 ID를 선택. `/health`는 LLM 실행 성공을 보장하지 않는다.
3. 터미널 A: `python -m app.main` (수강생은 아직 GET / 없음, `/docs` 사용). 터미널 B: `python -m tools.run_lab 01 --live --allow-paid-llm` (실제 Agent HTTP 요청 2건, 각각 모델 호출이 여러 번 발생할 수 있음; 응용/심화 Direct RAG 추가). 제목 Keyword가 없으면 `--keyword`로 교체. 기본값 예시가 DB와 맞지 않으면 같은 값을 모든 단계에 지정.
4. `outputs/db_before.json`, `baseline_T02.json`, `baseline_T05.json`과 `lab_01_live.json` 기록. 서버를 종료. AI 작업 복사본에는 이 자료나 .env를 포함하지 않는다.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
기존 프로젝트의 기준점이 없는 경우 완성 Backend를 제공하고 정상/미완료 기록을 구분한다.
