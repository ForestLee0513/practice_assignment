"""교육용 MCP 2025-06-18 stdio 서버. 로컬 프로세스의 표준 입출력으로만 통신합니다."""
import json, sys
from ai_core import Core, Table, Picture, Power
from pydantic import ValidationError

SPECS = {
    "classify_table": (Table, "table", "측정값 한 행을 분류합니다."),
    "classify_photo": (Picture, "image", "동물 사진 한 장을 분류합니다."),
    "forecast_power": (Power, "power", "과거 28일로 다음 날 소비량을 GWh로 예측합니다.")
}


def catalog():
    tools = []
    for name, (cls, task, desc) in SPECS.items():
        schema = cls.model_json_schema()
        schema["properties"].pop("task")
        schema["required"].remove("task")
        tools.append(dict(name=name, description=desc, inputSchema=schema))
    return tools


def call(core, params):
    name = params["name"]
    cls, task, _ = SPECS[name]
    try:
        req = cls(task=task, **params.get("arguments", {}))
        result = core.invoke(req)
        text = json.dumps(result, ensure_ascii=False)
        return {"content":[{"type":"text","text":text}], "isError":False}
    except (ValidationError, ValueError, TypeError):
        return {"content":[{"type":"text","text":"입력 이름, 길이, 순서와 단위를 확인하세요."}], "isError":True}


def serve():
    from lab import require
    require(7)
    core = Core()
    initialized = False
    for line in sys.stdin:
        reply = {"jsonrpc":"2.0", "id":None}
        try:
            msg = json.loads(line)
            method = msg["method"]
            if "id" not in msg:
                if method == "notifications/initialized":
                    initialized = True
                continue
            reply["id"] = msg["id"]
            if method == "initialize":
                reply["result"] = dict(protocolVersion="2025-06-18", capabilities={"tools":{}},
                                       serverInfo={"name":"day08-local","version":"1.0.0"})
            elif method == "ping":
                reply["result"] = {}
            elif not initialized:
                reply["error"] = {"code":-32600,"message":"Initialize first"}
            elif method == "tools/list":
                reply["result"] = {"tools":catalog()}
            elif method == "tools/call":
                reply["result"] = call(core,msg["params"])
            else:
                reply["error"] = {"code":-32601,"message":"Method not found"}
        except (KeyError, TypeError, ValueError):
            reply["error"] = {"code":-32602,"message":"Check parameters"}
        print(json.dumps(reply,ensure_ascii=True),flush=True)


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    serve()
