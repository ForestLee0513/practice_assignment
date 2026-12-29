"""경로와 업무를 분리한 규칙 기반 수업용 Agent입니다. 외부 LLM 키가 필요 없습니다."""
import argparse
import torch
from ai_core import samples, Core
from model_slot import forecast
from agent_tools import HttpModel,make_tools
from mcp_client import TOOL,session
from lab import require,save_result

class ToolAdapter:
    def __init__(self,provider):
        self.by_name={t.name:t for t in make_tools(provider)}

    def invoke(self,req):
        args=req.model_dump(mode="json",exclude={"task"})
        return self.by_name[TOOL[req.task]].invoke(args)

class ReportAgent:
    def __init__(self,provider):
        self.provider=provider

    def run(self,req):
        # 업무 유형은 사용자가 선택합니다. 언어 모델이 도구를 자동 선택하는 단계는 후속 수업입니다.
        if req.task=="power":
            return forecast(self.provider,req)
        return self.provider.invoke(req)

class ReviewAgent:
    def __init__(self,provider):
        self.provider=provider

    def review(self,req,original):
        # 동일한 모델과 입력을 다른 호출자가 다시 요청합니다. 출력 일치와 예측 정확도는 별개입니다.
        replay=self.provider.invoke(req)
        if replay!=original:
            raise AssertionError(f"{req.task} 응답 불일치")
        return replay

def demo(provider,data):
    author,reviewer=ReportAgent(provider),ReviewAgent(provider)
    rows=[]
    for req in data:
        result=author.run(req)
        reviewer.review(req,result)
        print("보고 → 재검사",result)
        rows.append(result)
    return rows

if __name__=="__main__":
    require(7)
    torch.set_num_threads(2)
    p=argparse.ArgumentParser()
    p.add_argument("--via",choices=["direct","tool","mcp","http","all"],default="all")
    p.add_argument("--base",default="http://127.0.0.1:8010")
    p.add_argument("--with-http",action="store_true",help="실행 중인 서버를 포함해 네 경로 대조")
    args=p.parse_args()
    data=samples()
    results={}
    if args.via in ("direct","all"):
        results["direct"]=demo(Core(),data)
    if args.via in ("tool","all"):
        results["tool"]=demo(ToolAdapter(Core()),data)
    if args.via in ("mcp","all"):
        with session() as shared:
            results["mcp"]=demo(shared,data)
    if args.via=="http" or (args.via=="all" and args.with_http):
        results["http"]=demo(HttpModel(args.base),data)
    first=next(iter(results.values()))
    if not all(x==first for x in results.values()):
        raise AssertionError("경로별로 동일한 모델·가중치·입력이 사용됐는지 점검하세요.")
    save_result("agent_"+args.via,results)
    print("두 호출자의 응답 확인 완료",list(results))
