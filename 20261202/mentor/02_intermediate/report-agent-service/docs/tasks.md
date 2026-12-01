# Live 업무 시나리오 (Day32 계약 유지)
예시 ID=63, Keyword=RAG. 먼저 `tools.check_report_db`로 유효 ID 확인. 제목 검색어가 실제 존재하는지 확인하고, `--report-id`, `--keyword`, `--missing-id`를 실제 값으로 동일하게 설정한다. JS 안전 정수 범위의 ID를 사용한다. Category는 전체(null). 이 질문들은 기존 TaskSpec의 지원 표현이다.
| ID | 질문 | 필요한 실제 Tool |
|---|---|---|
| T01 | 보고서 63번의 핵심 내용을 알려줘. | rag_search |
| T02 | 보고서 63번의 현재 인덱싱 상태를 알려줘. | lookup_status |
| T03 | 제목에 "RAG"가 들어간 보고서를 찾아줘. | search_by_title |
| T04 | 보고서 63번의 상세 정보를 알려줘. | get_report_detail |
| T05 | 보고서 유형별 등록 건수를 알려줘. | count_reports_by_category |
| T06 | 제목에 "RAG"가 들어간 보고서를 찾아서 첫 번째 보고서의 상세 내용을 알려줘. | search_by_title → get_report_detail |
| T07 | 보고서 63번의 핵심 내용과 현재 인덱싱 상태를 알려줘. | rag_search + lookup_status (독립 호출 순서 비고정) |
모든 난이도는 08에서 7개 실제 결과를 검증. 04/07에 수집한 결과는 같은 실행 기준에서 재사용 가능. LLM이 필요한 Tool을 실제로 실행하지 않으면 정상 완료가 아니다. 소스 ID/실제 SQL 값/Trace/업무 status를 대조한다. 제목 검색 반환 개수는 최대 5건이지 전체 검색 건수가 아니다. T06 첫 검색 결과 ID와 후속 상세 ID 및 Trace 순서를 확인한다. 서버 내부 Model round는 기존 Validator가 검사한다.
