# 강사용 해설
- 01: API Layer는 app/api·schemas, Service는 agent.py·services, AI/Tool은 rag·tools, Data Access는 db. Browser/서버/DB 프로세스와 외부 LLM 실행 위치 구분.
- 02: 전체 Category null. HTTP 200 업무 미완료 가능. sources는 RAG, tool_results는 SQL.
- 03: plan→build 승인→review→fix. 기술과 변경 범위/실제 실행 검증을 명시하고 .env/outputs/민감정보 금지.
- 04: app/static 3개와 main.py만 변경. index.html의 defer, app.js form submit, fetch JSON 및 FastAPI Router 호출을 시연.
- 05: setPending/finally, clearResult, fetchAgent의 세 종류 오류 경계를 설명. 실제 무한 재호출은 하지 않는다.
- 06: renderResult 및 Tool별 함수. checkResponse는 표시 구조 검사, 서버 Validator의 업무 판정을 대체하지 않음.
- 07: T01 GPU/RAG·외부 LLM, T06 선행 ID, T07 독립 호출. 실제 DB 결과와 UI를 대조.
- 08: 실제 캡처와 Fixture를 별도 증거로 확인. 미검증/실패를 완료로 기록하지 않는다.
참조 구현은 56p 최신 HTML의 34개 파일에 설명 주석만 추가. 학생 생성 코드가 같은 UI/함수명이어야 하는 것은 아니다. 모든 파일의 핵심 연동은 WORKFLOW_GUIDE와 주석으로 설명한다.
