# 실습 03. Requirements & AI Prompt
강의 23페이지 실습 안내 · 15분 · 03_advanced

## 학습 과제
빈 요구사항 양식으로 API 계약, 민감정보, 허용 범위, Acceptance Criteria를 직접 명시한 후 제공 예시와 비교.

## 진행 순서
1. `prompts/requirements.md`, `prompts/context.json`, `prompts/plan.md`를 확인. `docs/MAIN_PATCH.md`도 제공한다.
2. IDE AI의 파일 접근/Terminal 실행 권한을 제한하고 민감정보 없는 복사본만 열도록 한다. 일반 채팅형 도구에는 필요한 문서만 붙여넣는다.
3. 계획을 먼저 요청하고 예상 변경 파일·API 계약·실패 검증을 확인한다. AI Tool이 설치·실제 호출·DB 변경을 제안해도 승인하지 않는다.
4. `outputs/requirements.md`, `outputs/ai_worklog.md`에 요구사항과 승인된 계획을 적는다. `python -m tools.run_lab 03`은 Schema/보호 파일 자동 검사일 뿐 계획의 품질을 판정하지 않는다.

## 완료 기준
`expected/EXPECTED.md` 확인 후 `reports/review.md`에 직접 수행 결과를 작성한다. AI 생성 코드는 강사용 코드와 일치할 필요가 없다. API 계약·허용 변경 범위·실제 동작을 검증한다.

## 강사용 지도
AI 계획을 승인하기 전 변경 파일과 실행 권한을 먼저 확인한다.
