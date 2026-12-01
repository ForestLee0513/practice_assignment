# Day33 · AI Agent Service Integration — 02_intermediate (mentee)
강의자료 Architecture 보강본 56페이지, 8개 Chapter. 11/30~12/02 연속 프로젝트의 마지막 단계. AI가 Frontend를 생성하고 수강생이 설계·연동·검증한다. React/npm/Docker 사용 없음.

## 시작
압축은 C:/workspace처럼 짧은 경로에 푼다. 이 `report-agent-service` 폴더를 VS Code에서 열고 기존 CUDA venv 활성화. 이전 환경이 준비되어 있으면 재설치하지 않는다. 필요 시:
```bash
python -m tools.preserve_torch
python -m pip install -r requirements.txt -c outputs/torch_constraints.txt
python -m pip check
test -f .env || cp .env.example .env
```
기존 DB report_agent_lab·pgvector·저장 Vector·CUDA 모델 유지. .env는 실제 연결 정보와 API Key를 로컬에서만 설정하고 `LLM_MODEL=gpt-6-luna`로 지정한다. 기존 .env를 복사해 사용하는 경우에도 모델명을 확인한다. `python -m tools.check_environment`, `python -m tools.check_report_db --report-id 63`. 실제 적격 ID/부재 ID/Keyword 확인 후 모든 실습 명령에 같은 값 전달.

## 순차 실습
| 단계 | 페이지 | 폴더 | 목표 |
|---|---:|---|---|
| 01 | 8 | `labs/01_baseline` | Backend Baseline & Architecture |
| 02 | 17 | `labs/02_contract` | API Contract & Communication |
| 03 | 23 | `labs/03_prompt` | Requirements & AI Prompt |
| 04 | 31 | `labs/04_generate` | AI Code Generation & Integration |
| 05 | 38 | `labs/05_review` | Code Review & Error Handling |
| 06 | 44 | `labs/06_results` | Agent Result Visualization |
| 07 | 51 | `labs/07_integration` | End-to-End Integration & Debugging |
| 08 | 56 | `labs/08_verify` | Final Verification & Delivery |

01의 서버는 `/docs`에서 확인한다. 02~03은 AI에 API Context와 요구사항 전달, 계획 승인. 04에서 AI Tool이 static 3개 파일을 생성하고 MAIN_PATCH 적용. AI Tool에는 .env/실제 보고서/outputs가 없는 복사본과 prompts/만 전달. 05~06은 별도 Fixture 서버로 실패 및 결과 표시 검사. 07~08은 실제 Browser로 7개 업무 실행 및 검증. 자동 검사는 `python -m tools.run_lab 02`처럼 실행. 상세 명령은 labs별 README 참조.

### 실제 서버 및 Fixture 구분
```bash
# 별도 터미널 A: 실제 서버 (UI 생성 전에는 /docs)
python -m app.main
# 별도 터미널 B: 단계별 실제 검증
python -m tools.run_lab 01 --live --allow-paid-llm
# UI 생성 후, 실서버와 분리된 테스트용 서버
python -m tools.fixture_server
```
실제 UI http://127.0.0.1:8000/ · Fixture 제어 http://127.0.0.1:8010/__cases. Fixture는 실제 DB/LLM 호출 없음. 실제 8000 서버 종료 후 Fixture를 실행하고 Network URL을 확인한다. 실제 UI 요청에는 비용이 발생할 수 있다. `--allow-paid-llm`은 실행기의 추가 유료 호출 동의이며 Browser 전송은 사람이 결정한다. `tools.run_lab 04/07/08 --live`는 `outputs/live/Txx.json` 및 `python -m tools.record_capture Txx`로 등록한 같은 UI 버전의 실제 캡처를 재사용; 08은 Direct RAG 호출 1회 추가. `docs/VERIFY.md` 필독.

### 완료
정답 JavaScript와 일치할 필요 없음. 같은 API 계약과 완료 기준을 만족해야 한다. `prompts/acceptance.md` 및 단계별 review.md 작성. pytest skip은 미검증. `.env`, 실제 보고서 본문/로그, outputs는 외부 공유 금지.

## 수강생
Frontend 정답 파일은 제공하지 않는다. labs/04에서 AI Tool로 세 파일을 생성한다. 제공된 main.py 최소 Patch를 사용한다.
