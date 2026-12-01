# LangChain + FastAPI기반 백엔드 흐름

## 입력

### FastAPI

클라이언트에서 보내는 API 요청을 전달 받아 각 엔드포인트에 맞는 처리를 수행합니다.

### Pydantic

클라이언트에서 보낸 요청, Agent와 Retriever, LLM 등에서 발생하는 요청, 응답에 대해 데이터 검증 진행

### Agent

Retriever, LLM, Tool을 활용하여 클라이언트 요청에 대한 처리 수행하는 도구  
Agent에 등록된 도구는 모두 Agent에 등록된 LLM이 처리할 수 있는 범위 내에서 사용되며, 사용이 불가능한 경우 해당 프로세스를 건너뛰거나 이용 불가능한 상태에 대해 응답을 반환합니다.

## 시나리오별 처리과정

### 시나리오 1: RAG 정상 요청

#### 1. 클라이언트에서 RAG 요청을 FastAPI 엔드포인트로 전송

클라이언트에서 FastAPI으로 전달한 요청을 기반으로 services에서 각 엔드포인트 별 처리를 수행합니다.  
실제 요청 처리 전 Pydantic 에서 1차적으로 유효한 파라미터에 대해 검증합니다.

#### 2. services에서 실제 비즈니스 처리

services에서 필요에 따라 DB 추가 등의 처리를 repository에서 수행합니다.

#### 3. repository에서 DB처리

repository에서 DB 처리를 수행한 후 조회 요청이 필요한 경우, 아래와 같은 절차를 진행합니다.

#### 4. RAG 진행

1. (임베딩이 필요한 경우) Retriever를 통해 Vector화된 데이터를 조회 및 반환합니다.
2. (임베딩이 필요하지 않은 경우) Retriever를 생략 후 RDB에서 조회한 데이터를 반환합니다.
3. Retriever에서 반환된 데이터를 기반으로 Agent에 전달하여 LLM을 통해 최종 응답을 결정합니다.
4. Agent의 판단에 따라 추가 도구를 사용할지 결정 후 각 상황에 맞춰 등록된 Tool을 활용하여 응답을 생성합니다.
5. 3번에서 수행한 과정을 모두 완수했다면 Pydantic에서 1차로 검증 후 FastAPI를 통해 클라이언트로 반환합니다.

#### 5. FastAPI에서 클라이언트로 최종 응답 반환

완료된 RAG 요청에 대한 응답을 FastAPI를 통해 클라이언트로 전송합니다.

### 시나리오 2: RAG 요청 중 Retriever에서 데이터 조회 실패

#### 1. 클라이언트에서 RAG 요청을 FastAPI 엔드포인트로 전송

클라이언트에서 FastAPI으로 전달한 요청을 기반으로 services에서 각 엔드포인트 별 처리를 수행합니다.  
실제 요청 처리 전 Pydantic 에서 1차적으로 유효한 파라미터에 대해 검증합니다.

#### 2. services에서 실제 비즈니스 처리

services에서 필요에 따라 DB 추가 등의 처리를 repository에서 수행합니다.

#### 3. repository에서 DB처리

repository에서 DB 처리를 수행한 후 조회 요청이 필요한 경우, 아래와 같은 절차를 진행합니다.

#### 4. RAG 진행

1. (임베딩이 필요한 경우) Retriever를 통해 Vector화된 데이터를 조회 및 반환합니다.
2. (임베딩이 필요하지 않은 경우) Retriever를 생략 후 RDB에서 조회한 데이터를 반환합니다.
3. Retriever 조회 실패 시 아래와 같은 조건으로 에러 처리를 진행합니다.
   - Retriever 조회 실패 시, 실패 상태를 Agent에 전달하여 LLM을 통해 최종 응답을 결정합니다.
   - Retriever를 위한 벡터DB의 접근 불가 등의 사유로 서비스 가동 불가일 경우 exception을 발생 시켜 바로 FastAPI에서 클라이언트로 에러 응답을 반환합니다.

#### 5. FastAPI에서 클라이언트로 최종 응답 반환

완료된 RAG 요청 및 예외처리 결과에 대한 응답을 FastAPI를 통해 클라이언트로 전송합니다.

## 추가 부록

- 도구/업무에 대해 다중의 Agent가 필요한 경우 상황에 따라 LangGraph를 사용하고, Orschestration을 통해 Agent간의 협업을 진행합니다.
- Orschestration 서버를 별도로 가동할 때 통신하는 규약은 MCP입니다.
- 운영체제 등의 환경 차이를 **최대한** 극복하기 위해 Docker를 활용합니다.
- 관리해야 하는 Docker의 컨테이너가 많을 경우 상황에 따라 Kubernetis를 활용하기도 합니다.
