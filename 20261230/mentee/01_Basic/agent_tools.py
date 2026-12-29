"""같은 업무를 맡는 로컬 호출과 HTTP 호출을 교체하고 LangChain Tool로 연결합니다."""
import json
import httpx
from ai_core import Core, Table, Picture, Power, samples


class HttpModel:
    def __init__(self, base="http://127.0.0.1:8010"):
        self.url = base.rstrip("/") + "/ai-core/predict"

    def invoke(self, req):
        r = httpx.post(self.url, json=req.model_dump(mode="json"), timeout=15, trust_env=False)
        r.raise_for_status()
        return r.json()


def make_tools(provider):
    from langchain_core.tools import tool

    @tool
    def classify_table(values: dict[str,float]) -> dict:
        """저장된 열 이름과 원 측정값으로 표 한 행을 분류합니다."""
        return provider.invoke(Table(task="table", values=values))

    @tool
    def classify_photo(image_b64: str) -> dict:
        """JPEG 또는 PNG 사진 한 장의 Base64로 동물 종류를 분류합니다."""
        return provider.invoke(Picture(task="image", image_b64=image_b64))

    @tool
    def forecast_power(days: list[dict]) -> dict:
        """연속 28일의 date와 gwh 목록으로 다음 날 전력 소비량을 예측합니다."""
        return provider.invoke(Power(task="power", days=days))

    return [classify_table, classify_photo, forecast_power]


def run(provider):
    # Tool 선택 결과를 고정해 유료 LLM 없이 전송 경로만 재현합니다.
    tools = make_tools(provider)
    results = []
    for t, req in zip(tools, samples()):
        args = req.model_dump(mode="json", exclude={"task"})
        result = t.invoke(args)
        print(t.name, result)
        results.append(result)
    return results


if __name__ == "__main__":
    import sys
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--http",action="store_true")
    p.add_argument("--base",default="http://127.0.0.1:8010")
    opts=p.parse_args()
    run(HttpModel(opts.base) if opts.http else Core())
