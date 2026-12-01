# Postman 보조 검증
기존 Day32 API Collection/Environment를 그대로 사용한다. `agent.postman_collection.json`, `local.postman_environment.json` Import. localhost:8000 실제 서버만 대상. 유료 호출을 실행할 때만 `allow_paid_llm=true`, ID/keyword 실제 값 설정. Postman은 HTTP 계약 보조 검사이며 Browser UI의 E2E 성공을 증명하지 않는다. 이미 Browser에서 정상 캡처했다면 중복 유료 호출을 피한다.
