## LangGraph 소개

- LangChain vs LangGraph
  - LangChain: tool 선택 / 사용 권한을 AI가 제어하며 Agent를 제어하는 Framework (하네스 엔지니어링 위주)
  - LangGraph: LangChain에서 확장된 개념으로 State, Node, Edge로 Agent 및 Workflow를 구성하는 Framework (하네스 + 루프 엔지니어링 위주)
- 하네스 엔지니어링: AI가 **요청을 처리하는 과정을 엄격한 규칙으로 정의**해서 처리 시키는 에이전트 운영 시스템 설계 기법
- 루프 엔지니어링: 사용자가 **원하는 값을 얻을 때 까지 시도**하는 운영 시스템 설계 기법
- LangGraph 영역에서는 예외/조건 처리를 직접 정의 할 수 있음. 이후 LangChain에서는 tool 선택을 AI가 함
  - 필요에 따라 반복 처리, 즉각 종료 등을 제어(예시: AICC / 챗봇 등에서 Prompt Injection 방지)
  - LangGraph는 곧 **하네스 + 루프 엔지니어링**이라고 봐도 됨
- MCP(Model Context Protocol): 모델 간 통신을 할 수 있는 규약으로 2024년에 Anthropic에서 공개한 통신규약
  - MCP가 만능은 아님. 주로 모델 통신 간 발생하는 보안 예외, Hallucination(환각) 발생 가능성이 증가함
- 멀티 에이전트라고 무조건 LangGraph를 사용하지 않아도 됨
- 구조도
  ![architecture](./architecture.png)

## LangGraph의 구성요소 및 설계방법

- State
  - 한 Graph 실행에서 읽고 갱신하는 구조화된 업무 데이터.
  - State의 타입 선언 시 TypeDict를 통해 key/value 자료형 선언
- Node
  - State를 읽고 업무를 수행한 뒤 필요한 갱신을 반환하는 함수 등의 실행 단위.
- Edge
  - 다음 실행 지점을 연결하는 규칙.
- Graph
  - Node와 Edge로 관계와 구조를 나타내는 모델
- Workflow
  - 실행 순서, 조건을 직접 정한 흐름
- Orchestration
  - 여러 작업의 순서와 조건을 정하고 진행 상황에 따라 계속할지, 기다릴지, 종료할지 제어하는 일
- LangChain과 LangGraph의 동작 차이
  ![compare](./compare.png)
- 설계 순서는 주로 LangGraph 노드 통과 후 LangChain으로 진행하는 것이 수월한 경우가 많음. (만능은 아님)
- Node 단위를 최소 함수 단위로 만들면 설계하기 편함
- 같은 Node로 되돌아오는 경로가 있을 수 있음. LangGraph는 반드시 DAG(단방향 비순환 그래프)라는 뜻이 아님.

## Edge / Reducer

- Edge
  - 다음 실행 지점을 연결하는 규칙.
- Edge 구성 시 `START` / `END` 문으로 시작과 끝을 구분하며 이는 LangGraph의 예약어로 정의되어 있음
- State Graph의 전체적인 흐름은 State Graph 인스턴스 생성 → node 등록 → 흐름에 따른 Edge 등록 → Compile → 빌드된 State Graph를 invoke로 실행
- 여기서 정의된 compile은 기계어 번역을 뜻하는게 아닌, Graph 구조 확인 후 실행용 객체로 만드는 과정임
- 코드를 볼 때 오버랩처럼 보면 편함
  - 코드
    ```python
    ...
    add_node("a", a) # 매서드 자체로 node명을 구성하는게 권장됨.
    add_node("b", b)
    add_edge(START, "a")
    add_edge("a", "b")
    add_edge("b", END)
    graph_builder.compile()
    ```
  - 실제 흐름
    ```python
    1. node a 등록
    2. node b 등록
    3. edge 흐름에 따른 등록
    [START] -> [A]
               [A] -> [B]
                      [B] -> [END]
    4. graph compile
    5. 빌드된 graph invoke
    ```
- Reducer: 키 별 현재 값과 반환한 업데이트를 어떻게 합칠지 정하는 함수
  - graph 구성 시 내부적으로 state를 처리하는 단계라 기초 단계에서는 크게 신경 쓰지 않아도 됨.

## 조건 분기, Routing

- Conditional Edge: 현재 Edge에 따라 다음 경로를 선택하는 Edge
- 고정 Edge: 조건에 상관없이 항상 실행되는 Edge
- Conditional Edge 분류 방법
  - 규칙 기반: 온톨로지에 따라 다음 Edge를 구분하기도 함 (조건문 if문 / redis 기반 캐시 저장 등..)
  - 분류 모델 기반: 학습한 모델의 분류값으로 분기 (프로젝트를 이해하는 모델)
  - LLM 기반: 모델이 작업 유형을 구조화해 제안 (사용자의 쿼리를 이해하는 모델)
- 분류 실패 시 Agent를 정상적으로 종료시키기 위해 미분류 카테고리는 unsupported node를 대응하기도 함
- Conditional만 사용할 경우 단어 기준으로만 판별하므로 ‘보고서 삭제해’ 등 복합적으로 이해해야하는 부분의 판별에는 분류모델/LLM이 필요함. 이를 위해 실제로는 LangChain도 같이 활용하기도 함
- 고정 / 조건 edge의 처리 기준은 현실의 업무 정의 과정을 생각하면 편함. (이 때 edge의 가지 개수는 확장되거나 축소되기도 함.)
- 흐름은 아래와 같다.
  1. 조건 분류를 위한 함수 추가
  2. 조건에 따라 어떤 매서드를 실행할 지 key-value dict 추가
  3. 조건에 따라 실행할 node를 등록
  4. `add_conditional_edge` 를 각 분기에 맞춰 `conditional_edge이름` / `조건 분류를 위한 함수` / `조건 분류에 따른 router` 순서로 매서드를 넣어 조건 edge 추가
  5. compile
  6. invoke

  ```python
  from typing import Annotated, Literal, TypedDict
  from operator import add
  from langgraph.graph import StateGraph, START, END

  Task = Literal["report", "power", "help", "unsupported"]

  class State(TypedDict):
      query: str
      task: Task
      answer: str
      trace: Annotated[list[str], add]

  def classify(state: State) -> dict:
      text = state["query"].strip()
      if "보고서" in text and "전력" in text:
          task = "unsupported"  # 여러 업무가 섞이면 명확화
      elif "보고서" in text:
          task = "report"
      elif "전력" in text:
          task = "power"
      elif "안내" in text or "기능" in text:
          task = "help"
      else:
          task = "unsupported"
      return {"task": task, "trace": ["classify"]}

  def choose(state: State) -> Task:
      return state["task"]

  def report(state: State) -> dict:
      return {"trace": ["report"], "answer": "보고서 경로 (모의)"}

  def power(state: State) -> dict:
      return {"trace": ["power"], "answer": "전력 경로 (모의)"}

  def help_node(state: State) -> dict:
      return {"trace": ["help"], "answer": "보고서 또는 전력 기능을 요청하세요."}

  def unsupported(state: State) -> dict:
      return {"trace": ["unsupported"], "answer": "지원 업무를 하나씩 명확하게 요청하세요."}

  builder = StateGraph(State)
  builder.add_node("classify", classify)
  builder.add_node("report", report)
  builder.add_node("power", power)
  builder.add_node("help", help_node)
  builder.add_node("unsupported", unsupported)
  builder.add_edge(START, "classify")
  builder.add_conditional_edges("classify", choose, {
      "report": "report", "power": "power",
      "help": "help", "unsupported": "unsupported",
  })
  for name in ("report", "power", "help", "unsupported"):
      builder.add_edge(name, END)
  graph = builder.compile()

  if __name__ == "__main__":
      for q in ("보고서 조회", "전력 예측", "기능 안내", "보고서 전력", "기타"):
          print(graph.invoke({"query": q, "task": "unsupported", "answer": "", "trace": []}))
  ```

## Loop / 종료 조건

- Loop: 업무의 실행 경로가 일부 Node로 되돌아가 반복되는 구조
- Agent에서 Loop가 필요한 이유는 작업이 완료되지 않았다면 재시도 또는 다른 처리로 이어갈 수 있기 때문임
- Retry: 일시적 실패 후 제한된 범위에서 추가 시도
- 종료 조건이 없으면 무한정 반복될 수 있어 횟수로 제한하거나 응답에 특정 키워드가 감지될 때 종료하기도 함
- cycle / 순환: 같은 Node로 되돌아오는 경로가 있는 Graph 구조
- 상황에 따라 Loop 조건이 달라질 수 있음 (예: 입력이 ‘보고서 호출 10회’인데 loop 상한이 5회로 제한 됐을 때 일시적 상향)
  - 조건 변경 분류 중 자연어 처리를 위해 LLM을 활용하기도 함
  - 루프 중 이전 상태와 상태를 주고받기 위해 MCP를 활용하기도 함 (이전 상태 전달 중 복잡도를 낮추기 위함)
- 업무 제한 vs recursion limit 차이
  - 업무 제한: 노드 호출 제한
  - recursion limit: graph 호출 제한
