"use strict";
// [준비] index.html의 id와 연결한다. defer로 HTML Parsing 후 실행되므로 form을 참조할 수 있다.
const $ = id => document.getElementById(id);
const form = $("ask-form");
const send = $("send");
let pending = false;
class UiError extends Error {} // 직접 정의한 안전한 사용자 안내

const STATES = {
  completed: "업무 완료",
  insufficient_evidence: "조건에 맞는 결과 또는 근거가 부족합니다.",
  incomplete: "전체 업무를 완료하지 못했습니다. 확인된 결과만 표시합니다."
};
const SQL_TOOLS = ["lookup_status", "search_by_title", "get_report_detail", "count_reports_by_category"];
const TOOLS = ["rag_search", ...SQL_TOOLS];
const CATEGORIES = ["EXPERIMENT", "DAILY_WORK", "RESEARCH_PLAN", "DATA_PROCESSING", "PROMPT", "MEETING"];
const ERROR_MESSAGES = {
  VALIDATION_ERROR: "질문·보고서 ID·검색 조건을 확인하세요.",
  DB_UNAVAILABLE: "서버의 DB 연결 및 권한을 확인하세요.",
  GPU_UNAVAILABLE: "서버의 CUDA 환경을 확인하세요.",
  EMBEDDING_UNAVAILABLE: "Embedding 모델 또는 유효 Vector를 확인하세요.",
  RERANKER_UNAVAILABLE: "Reranker 모델 및 GPU 환경을 확인하세요.",
  LLM_UNAVAILABLE: "서버의 LLM 설정·인증·요청 제한을 확인하세요.",
  LLM_TIMEOUT: "LLM 응답 시간 제한을 초과했습니다.",
  EXECUTION_LIMIT: "서버 실행 상한을 초과했습니다.",
  OUTPUT_CONTRACT_ERROR: "모델 출력 검증에 실패했습니다.",
  TOOL_CONTRACT_ERROR: "Tool 실행 결과 검증에 실패했습니다.",
  CONFIG_INVALID: "서버 환경설정을 확인하세요.",
  NOT_IMPLEMENTED: "서버의 TODO 구현 상태를 확인하세요.",
  INTERNAL_ERROR: "서버 내부 처리 오류입니다."
};

// [UI State] data-state는 styles.css의 상태 Selector와 연결된다. 화면 상태와 HTTP/업무 상태는 별개이다.
function setNotice(state, message) {
  $("notice").dataset.state = state; // CSS가 상태에 따라 색을 선택
  $("notice").textContent = message;
}
// [요청 전후] 입력과 전송 버튼을 함께 잠근다. 현재 화면의 중복 제출만 막는다. finally에서 복구한다.
function setPending(value) {
  pending = value;
  send.disabled = value;
  $("question").disabled = value;
  $("category").disabled = value;
  send.textContent = value ? "처리 중..." : "전송";
  form.setAttribute("aria-busy", String(value));
}
// [요청 경계] 새 요청/실패 때 이전 결과를 지워 다른 Request의 답변이 남지 않게 한다.
function clearResult() {
  $("result").hidden = true;
  for (const id of ["answer", "sources", "trace", "tool-results", "meta"]) {
    $(id).replaceChildren(); // 이전 요청의 결과를 제거
  }
}
// [안전한 표시] DB·모델 문자열은 신뢰할 수 없는 데이터이다. textContent는 문자열을 HTML로 실행하지 않는다.
// ??는 null/undefined만 대체하므로 0건과 false도 그대로 표시한다.
function appendText(parent, tag, value, className = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = String(value ?? "—"); // 데이터는 HTML로 해석하지 않음
  parent.append(node);
  return node;
}
// [SQL 데이터 표시] headers와 rows를 실제 DOM 노드로 변환한다. HTML 문자열 연결 대신 안전한 노드 생성.
function addTable(parent, headers, rows) {
  const wrap = document.createElement("div");
  wrap.className = "table-wrap";
  const table = document.createElement("table");
  const head = table.createTHead().insertRow();
  for (const header of headers) appendText(head, "th", header);
  const body = table.createTBody();
  for (const values of rows) {
    const tr = body.insertRow();
    for (const value of values) appendText(tr, "td", value);
  }
  wrap.append(table);
  parent.append(wrap);
}

// UI에서 읽는 필드의 구조만 검사한다. 업무 완료/Citation은 서버가 판정한다.
const isRecord = value => value !== null && typeof value === "object" && !Array.isArray(value);
const isText = value => typeof value === "string";
const isCategory = value => CATEGORIES.includes(value);
function requireShape(ok) {
  if (!ok) throw new UiError("서버 응답 형식이 Agent API 계약과 다릅니다.");
}
// [숫자 계약] PostgreSQL BIGINT는 JS Number의 안전 정수보다 클 수 있다. 반올림된 ID를 정상 표시하지 않는다.
function requireInteger(value, minimum = 1) {
  requireShape(Number.isInteger(value) && value >= minimum);
  if (!Number.isSafeInteger(value)) {
    throw new UiError("정수 값의 정확한 표시를 보장할 수 없습니다.");
  }
}
function checkTitleRow(row) {
  requireShape(isRecord(row) && isText(row.title) && isCategory(row.category_code));
  requireInteger(row.report_id);
}
// [Input] AskResponse.tool_results[].data. tool 이름별 구조가 다르므로 분기한다.
// Backend(app/schemas/agent.py)의 discriminated union과 대응하며 실제 DB 사실성 검증은 서버의 책임이다.
function checkSqlData(tool, data) {
  requireShape(isRecord(data));
  if (tool === "lookup_status") {
    requireShape(["found", "not_found", "error"].includes(data.status));
    requireInteger(data.report_id);
    if (data.status === "found") {
      requireShape(isCategory(data.category_code) &&
        ["pending", "ready", "failed"].includes(data.index_status) && isText(data.index_status) &&
        typeof data.embedding_fresh === "boolean");
      requireInteger(data.revision);
    }
  } else if (tool === "search_by_title") {
    requireShape(["found", "not_found"].includes(data.status) && isText(data.keyword) &&
      Array.isArray(data.rows) && data.rows.length <= 5 &&
      (data.status === "found") === (data.rows.length > 0));
    data.rows.forEach(checkTitleRow);
  } else if (tool === "get_report_detail") {
    requireShape(["found", "not_found"].includes(data.status));
    requireInteger(data.report_id);
    if (data.status === "found") {
      checkTitleRow(data.row);
      requireInteger(data.row.revision);
      requireShape(data.row.report_id === data.report_id && isText(data.row.content_preview) &&
        Array.from(data.row.content_preview).length <= 3000 && typeof data.row.truncated === "boolean");
    } else requireShape(data.row == null); // 없는 상세 결과에는 row가 없거나 null
  } else if (tool === "count_reports_by_category") {
    requireShape(data.status === "found" && Array.isArray(data.rows) && data.rows.length > 0);
    for (const row of data.rows) {
      requireShape(isRecord(row) && isCategory(row.category_code));
      requireInteger(row.report_count, 0); // 0건도 정상 수치
    }
  }
}
// [HTTP 응답 → DOM] API Response의 필수 표시 필드와 중첩 구조를 확인한다.
// 서버의 Validator·Ledger 검증을 대체하지 않는다. Citation ID 구조 검사와 답변 사실성도 구별한다.
function checkResponse(data) {
  requireShape(isRecord(data) && isText(data.status) && Object.hasOwn(STATES, data.status) &&
    isText(data.answer) && isText(data.request_id) && Number.isFinite(data.latency_ms) && data.latency_ms >= 0 &&
    [data.sources, data.tool_trace, data.tool_results].every(Array.isArray) &&
    isRecord(data.validation) && typeof data.validation.citations_match_context === "boolean" &&
    typeof data.validation.required_tools_observed === "boolean");
  for (const source of data.sources) {
    checkTitleRow(source);
    requireInteger(source.revision);
    requireShape(isText(source.source_id) && source.source_id === `RPT-${source.report_id}`);
  }
  for (const trace of data.tool_trace) {
    requireShape(isRecord(trace) && TOOLS.includes(trace.tool) && isText(trace.tool_call_id) &&
      ["found", "not_found", "error"].includes(trace.status));
  }
  for (const result of data.tool_results) {
    requireShape(isRecord(result) && SQL_TOOLS.includes(result.tool) && isText(result.tool_call_id));
    checkSqlData(result.tool, result.data);
  }
}

// [STEP 3] Form에서 만든 payload → 같은 Origin의 POST /api/v1/agent/ask.
// app/api/agent.py → Runtime.agent.ask → app/agent.py → 등록 Tool → Validator.
// Model/GPU/SQL은 Python Backend가 실행한다. Browser는 DB/LLM Key에 접근하지 않는다.
// Output: 실제 HTTP 2xx + JSON + 표시 계약 검사 완료 데이터. 실패하면 UiError.
async function fetchAgent(payload) {
  let response;
  try {
    // 상대 경로: 현재 페이지와 같은 Origin의 FastAPI를 호출한다.
    // HTTP 요청은 JSON 문자열을 Body로 보낸다. await는 Promise 결과를 기다리지만 브라우저 전체를 멈추지 않는다.
    response = await fetch("/api/v1/agent/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
  } catch {
    throw new UiError("HTTP 응답을 받지 못했습니다. 서버·네트워크·Console을 확인하세요.");
  }
  // 헤더 수신 이후에도 Body 읽기/JSON Parsing이 실패할 수 있다.
  let data;
  try {
    // [STEP 4] 서버가 보낸 Body를 비동기로 읽고 JS 객체로 변환한다. 헤더 수신과 Body 성공은 다르다.
    data = await response.json();
  } catch (error) {
    if (response.ok) {
      throw new UiError(error instanceof SyntaxError
        ? "서버 응답이 올바른 JSON이 아닙니다."
        : "응답 Body를 읽지 못했습니다.");
    }
    data = null; // HTTP 오류라면 JSON이 없어도 Status를 보존한다.
  }
  // fetch는 422/503/504 응답 자체만으로 reject되지 않는다.
  if (!response.ok) {
    const code = data?.error?.code;
    const known = typeof code === "string" && Object.hasOwn(ERROR_MESSAGES, code);
    const message = known ? `${code} · ${ERROR_MESSAGES[code]}` : "서버 응답 오류입니다.";
    throw new UiError(`HTTP ${response.status} · ${message}`);
  }
  // HTTP 2xx는 업무 completed와 별개. 형식 검사 후 실제 업무 status를 그대로 전달한다.
  checkResponse(data);
  return data;
}

// [RAG] Source ID, title, category, revision을 응답에서 직접 표시한다. SQL 업무의 빈 sources는 정상이다.
function renderSources(sources) {
  const parent = $("sources");
  if (!sources.length) appendText(parent, "p", "반환된 RAG 출처 없음");
  else addTable(parent, ["Source ID", "제목", "Category", "Revision"],
    sources.map(s => [s.source_id, s.title, s.category_code, s.revision]));
}
// [Trace] 검증된 실행 요약이며 실시간 진행률이나 모든 모델 요청의 로그가 아니다.
function renderTrace(trace) {
  const parent = $("trace");
  if (!trace.length) appendText(parent, "p", "검증된 Tool 실행 기록 없음");
  else addTable(parent, ["Tool", "결과 상태", "Tool Call ID"],
    trace.map(t => [t.tool, t.status, t.tool_call_id]));
}
// [SQL] tool_call_id로 실행 기록과 대응. Tool의 found/not_found/error와 전체 업무 status는 별개.
// 조회값은 answer 문자열에서 추측하지 않고 tool_results의 실제 구조를 사용한다.
function renderToolResults(results) {
  const parent = $("tool-results");
  if (!results.length) appendText(parent, "p", "구조화된 SQL 결과 없음");
  for (const item of results) {
    const d = item.data;
    const section = appendText(parent, "section", "", "tool-result");
    appendText(section, "h3", `${item.tool} · ${d.status}`);
    appendText(section, "p", `Call ID: ${item.tool_call_id}`, "hint");
    if (d.status !== "found") {
      appendText(section, "p", "조회 결과 없음 또는 업무 실패");
      continue;
    }
    // tool에 따라 data의 구조가 다르다 (Day32 discriminated union).
    switch (item.tool) {
      case "lookup_status":
        addTable(section, ["보고서 ID", "Category", "Index status", "Revision", "Embedding fresh"],
          [[d.report_id, d.category_code, d.index_status, d.revision, d.embedding_fresh]]);
        break;
      case "search_by_title":
        appendText(section, "p", `검색어: ${d.keyword} · 반환 ${d.rows.length}건 (최대 5건)`);
        addTable(section, ["보고서 ID", "제목", "Category"],
          d.rows.map(r => [r.report_id, r.title, r.category_code]));
        break;
      case "get_report_detail":
        appendText(section, "p", `${d.row.report_id} · ${d.row.title}`);
        appendText(section, "p", `${d.row.category_code} · Revision ${d.row.revision}`, "hint");
        appendText(section, "p", d.row.content_preview, "multiline");
        appendText(section, "p", d.row.truncated ? "본문 Preview (3,000자 제한으로 잘림)" : "본문 Preview (길이 제한에 의한 잘림 없음)", "hint");
        break;
      case "count_reports_by_category":
        addTable(section, ["Category", "등록 건수"],
          d.rows.map(r => [r.category_code, r.report_count]));
        break;
    }
  }
}
// [STEP 5] 검증된 JSON → answer, Sources, Trace, SQL 영역 및 상태 표시.
// 서버 Meter와 Browser 요청·파싱·검사 시간은 측정 범위가 다르다. 전체 rendering 완료 시간은 아니다.
function renderResult(data, elapsed) {
  $("answer").textContent = data.answer;
  renderSources(data.sources);
  renderTrace(data.tool_trace);
  renderToolResults(data.tool_results);
  $("meta").textContent = `Request ID: ${data.request_id}\n` +
    `업무 상태: ${data.status} · 서버 Meter: ${data.latency_ms.toFixed(1)} ms · Browser 요청·파싱·검사: ${elapsed.toFixed(1)} ms\n` +
    `Citation ID 검사: ${data.validation.citations_match_context} · 필수 Tool 실행 확인: ${data.validation.required_tools_observed}`;
  $("result").hidden = false;
  setNotice(data.status, STATES[data.status]);
}

// [STEP 1] form submit이 전체 실행의 진입점이다. index.html의 type=submit과 연결.
// 성공/실패 공통 정리는 finally, 에러 원문은 노출하지 않는다.
form.addEventListener("submit", async event => {
  event.preventDefault(); // 브라우저의 기본 폼 제출/페이지 이동 방지
  if (pending) return; // 같은 화면의 중복 제출 방지
  clearResult();
  // [STEP 2] UI 값 → AskRequest(question, category_code). 전체 선택은 null.
  const question = $("question").value.trim();
  const category = $("category").value || null;
  // JS의 UTF-16 length 대신 코드포인트 수를 사용해 Python의 길이 계약에 가깝게 검사한다. 서버 검증은 항상 별도.
  const length = Array.from(question).length;
  if (length < 5 || length > 1000) {
    setNotice("error", "질문은 공백 제거 후 5~1,000자여야 합니다.");
    return;
  }
  // 실제 API 요청 전에 잠금. 서버 전체 동시성 정책이나 취소/Deadline 구현은 아니다.
  setPending(true);
  setNotice("loading", "Agent가 업무를 처리하고 있습니다.");
  const start = performance.now();
  try {
    const data = await fetchAgent({ question, category_code: category });
    // Backend 결과는 검증 뒤 DOM으로 전달. SQL 부분 결과를 완료로 바꾸지 않는다.
    renderResult(data, performance.now() - start);
  } catch (error) {
    clearResult();
    // 예외 원문/stack/응답 HTML을 표시하지 않는다. 직접 정의한 Error만 전달한다.
    const safe = error instanceof UiError;
    setNotice("error", safe ? error.message : "응답 표시 중 오류가 발생했습니다.");
  } finally {
    // [STEP 6] 성공/실패 모두 다음 독립 요청을 받을 수 있도록 복구한다.
    setPending(false); // 성공/실패 모두 입력을 다시 허용
  }
});
