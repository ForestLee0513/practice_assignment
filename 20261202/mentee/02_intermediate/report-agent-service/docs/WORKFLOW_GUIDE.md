# WORKFLOW GUIDE — 전체 연동 설명
## 1. 실행 위치와 책임 (5~7p)
Browser는 HTML/CSS/JS를 실행한다. Python/Uvicorn이 HTTP 요청을 받아 FastAPI Router로 전달한다. Runtime은 프로세스 단위로 재사용되며 DB는 별도 PostgreSQL 프로세스, GPU는 로컬 추론 자원, Chat Model은 외부 API다. Layer는 논리적 책임 분리이며 모든 요청이 같은 경로를 거치는 것은 아니다.
```
Browser (Presentation) --HTTP--> FastAPI (API + Pydantic)
                                  |-- Runtime (Application)
                                  |-- AgentService / RagService (Service)
                                      |-- Tool / RAG (AI Core)
                                      |-- Repository --SQL--> PostgreSQL
                                      |-- Embedding/Reranker --> CUDA
                                      |-- Chat Model --HTTPS--> LLM API
```
## 2. 최초 화면 로드 (25~27p)
`python -m app.main` → create_app() → Router 등록 / GET /, mount /static → Browser GET / → FileResponse(index.html) → Browser가 CSS/JS 별도 GET → defer된 JS가 DOM과 이벤트를 연결. 이 과정 자체에는 모델 호출이 없다. 상대 URL은 같은 Origin을 호출한다. 별도 포트 배포/CORS/Reverse Proxy/SSE/WebSocket은 비교 개념으로 구현하지 않는다.
## 연결 설명 활동지
강의 46·47p를 보고 Browser → FastAPI → Agent → Tool → Validator → Browser 순서와 실제 파일·입출력을 작성한다. SQL 전용 및 RAG 경로를 각각 비교한다.
