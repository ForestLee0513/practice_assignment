# 실제 검증 및 증거 보관
**Fixture와 Live는 절대 혼용하지 않는다.**
- Fixture: `python -m tools.fixture_server` → http://127.0.0.1:8010/__cases 에서 사례 선택, 질문 복사, 새 탭의 UI에서 사례에 지정된 Category로 전송(기본 전체/null). `/__last`는 수신한 요청이 정확한지와 요청 수를 보여 준다. `X-Day33-Mode: fixture` 확인. 테스트 서버는 app/Runtime을 import하지 않고 DB/LLM에 접속하지 않는다. 실제 UI에 가짜 응답 fallback 금지. 제어 화면은 UI와 별도이며 8010을 실서버로 사용하지 않는다.
- Live: `python -m app.main` → http://127.0.0.1:8000/ . F12 Network에서 실제 POST, Request Payload/Response/Status 확인. UI에서 수강생이 명시적으로 전송하는 요청에는 유료 LLM 호출이 발생할 수 있다. 테스트용 Network 실패를 Live에서 반복하지 않는다.
- 각 T01~T07은 `docs/tasks.md`의 질문을 사용. 지정 보고서 ID/Keyword로 바꾼 경우 실행기에도 같은 값을 전달. Category는 전체(null). 실제 응답 JSON을 Network의 Response 탭에서 복사해 UTF-8 `outputs/live/T01.json` 등으로 저장. 실행 화면과 Response를 함께 대조해 `outputs/verification.md`에 결과 및 요청 ID를 기록. 서버가 completed가 아니면 실패/미완료로 기록한다. 임의 편집/Fixture 저장 금지.
- `tools.run_lab 04/07/08 --live`는 저장된 실제 응답의 계약과 DB를 독립 비교한다. 스크립트만으로 캡처의 출처와 DOM 표시를 증명할 수 없으므로 실제 URL·Network·UI를 수강생이 확인한다. 08에서는 Direct RAG 1회(유료)와 422를 추가 확인. 별도 실제 요청의 시간이 달라 DB가 변하면 불일치가 생길 수 있다. 다른 사용자 변경 여부 확인 후 새 기준점에서 재검증. 데이터 수정/재인덱싱 금지.
- `outputs/`에는 실제 DB 조회/본문이 포함될 수 있으므로 Git/외부 AI Tool/공개 공유 금지. 검수 결과 요약만 민감정보 제거 후 제출한다. `.gitignore`는 AI Tool 접근 제한이 아니다. AI 사용 시 .env/outputs/민감 파일 없는 작업 복사본을 열고, 제공한 prompts만 전달. 적용 후 로컬에서 .env 설정·Live 실행.

Fixture를 실행하기 전에 실제 8000 서버를 종료한다. Network의 Request URL이 현재 Fixture Origin(8010)인지 확인한다. AI 생성 코드의 외부 URL/스크립트·자동 호출 여부를 먼저 검토한다. Fixture 서버는 임의 JS의 모든 네트워크 요청을 차단하는 Sandbox가 아니다.

## 캡처 등록 및 변경 후 재검증 (강의 56p)
실제 Browser에서 Network·DOM을 대조한 뒤 Response JSON을 `outputs/live/T05.json` 등으로 저장하고 같은 터미널에서 다음 명령을 실행한다.
```bash
python -m tools.record_capture T05
# ID 또는 Keyword를 바꾼 경우 모든 명령에 같은 옵션 사용
# python -m tools.record_capture T05 --report-id 64 --keyword RAG
```
각 T01~T07을 같은 방식으로 등록하면 `Txx.meta.json`에 질문/조건, Response Hash 및 현재 UI 파일 Hash를 저장한다. 등록 시 8000 서버가 현재 로컬 UI 파일과 동일한 내용을 제공하는지 GET으로 검사하며 유료 호출은 하지 않는다. 변경·누락·다른 조건은 자동 Live 검증에서 거절된다. 코드 변경 시 영향 기능을 다시 검증한다(자동 검사는 보수적으로 이전 UI 버전 전체의 캡처를 거절). JSON을 임의 수정하거나 이전 캡처에 새 버전 기록만 덧붙여 통과시키지 않는다. **등록 기록은 캡처의 진위를 증명하는 인증이 아니므로 반드시 사람이 Network/DOM을 대조해야 한다.** 재호출 비용이 발생할 수 있다.

제공된 tools/tests/fixtures 및 기준 API Context는 AI가 수정하지 않도록 Hash로 비교한다. 심화에서 직접 추가하는 테스트는 별도 `student_tests/` 등에 저장하고 실행 명령·결과를 기록한다. 배포 manifest를 임의 수정하지 않는다. 이 비교는 신뢰할 수 있는 ZIP을 기준으로 한 변경 탐지이며 보안 Sandbox나 위변조 방지 서명은 아니다.
