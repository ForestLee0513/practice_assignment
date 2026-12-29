"""실제 HTTP 호출. 같은 폴더에서 별도 터미널로 서버를 실행하세요."""
import json
from pathlib import Path
import httpx
from ai_core import samples, ROOT, Core
from agent_tools import HttpModel


if __name__ == "__main__":
    import sys
    base = sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8010"
    from lab import require,save_result
    require(7)
    calls=[]
    local, remote = Core(), HttpModel(base)
    for req in samples():
        out = remote.invoke(req)
        print("HTTP 200",out)
        assert out == local.invoke(req), "서버와 로컬의 설정 및 가중치가 같은지 확인하세요."
        calls.append(out)
        if req.task != "image":
            save_result(req.task+"_request", req.model_dump(mode="json"))
    bad = samples()[-1].model_dump(mode="json")
    bad["days"].pop()
    resp = httpx.post(remote.url, json=bad, timeout=15, trust_env=False)
    print("27일 입력",resp.status_code)
    assert resp.status_code == 422

    save_result("http",dict(results=calls,invalid=422))
