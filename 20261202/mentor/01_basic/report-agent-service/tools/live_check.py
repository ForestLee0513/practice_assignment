"""Live 검증: 브라우저에서 저장한 응답을 재사용해 불필요한 LLM 재호출을 피한다.
DB 조회는 기존 Database.read()로 읽기 전용. 캡처의 실제 출처는 사람이 Network로 확인한다.
"""
import argparse,json
from pathlib import Path
from tools.common import ROOT,OUTPUT,require,save,failure,print_failure,expect_http,check_response_error,response_summary
from tools.live_contract import scenarios,validate_live
from tools.verify import verify_answer
from tools.record_capture import check_record, check_served_ui


def begin(progress, phase, case=None, required=None, endpoint=None):
    progress.clear()
    progress['phase']=phase
    if case is not None:progress['case']=case
    if required is not None:progress['required_tools']=sorted(required)
    if endpoint is not None:progress['endpoint']=endpoint
    print('[Live]',phase,case or '',endpoint or '',flush=True)


def direct(client,rid,progress=None):
    progress={} if progress is None else progress
    begin(progress,'direct_rag','Direct RAG',endpoint='/api/v1/rag/ask')
    from app.schemas.rag import RagAskResponse
    from app.schemas.agent import ModelAnswer
    from app.services.validator import citation_ids
    r=client.post('/api/v1/rag/ask',json={'question':f'보고서 {rid}번의 핵심 내용을 알려줘.'})
    expect_http(r,200,'direct_http')
    raw=r.json();check_response_error(raw);progress['response']=response_summary(raw);save('direct_rag.json',raw)
    dr=RagAskResponse.model_validate(raw)
    require(dr.status=='completed' and {s.report_id for s in dr.sources}=={rid},'direct_rag_report')
    ids=[s.source_id for s in dr.sources]
    require(citation_ids(ModelAnswer(status=dr.status,answer=dr.answer,source_ids=ids),ids),'direct_citation')
    return {'request_id':dr.request_id,'status':dr.status}


def capture(case,repo,rid,keyword,required,q,progress=None):
    progress={} if progress is None else progress
    begin(progress,'browser_capture',case,required)
    # Network의 Response JSON만 복사한다. 응답 본문은 outputs/에서 로컬 관리.
    # 강의 56p: 동일 UI 버전 및 동일 Task 조건의 캡처만 재사용한다.
    raw=check_record(case,rid,keyword)
    check_response_error(raw);progress['response']=response_summary(raw)
    # 교육용 강의 Fixture ID는 실제 실행 증거가 아니다.
    from uuid import UUID
    try:UUID(raw['request_id'])
    except (ValueError,KeyError,TypeError):require(False,'capture_not_live_request_id')
    progress['phase']='capture_db_comparison'
    out=validate_live(raw,required,rid,repo,keyword)
    progress['phase']='capture_final_verification'
    verify_answer(raw,required,rid)
    return {'case':case,'request_id':out.request_id,'status':out.status,'tools':[t.tool for t in out.tool_trace],
            'latency_ms':out.latency_ms,'mode':'browser_capture_contract_and_db_check'}


def execute(a,progress=None):
    progress={} if progress is None else progress
    begin(progress,'preflight')
    import httpx
    from app.core.settings import load_settings
    from app.db.connection import Database
    from app.db.repository import Repository
    from tools.check_report_db import check_ids
    from tools.check_changes import inspect
    require(inspect(baseline=a.lab==1)['status']=='passed','change_scope')
    require(1<=a.report_id<=9007199254740991,'browser_safe_report_id')
    require(1<=len(a.keyword)<=100 and a.keyword==a.keyword.strip() and not any(x in a.keyword for x in ('"','\n','\r')),'keyword_invalid')
    if a.lab in (1,8):require(a.allow_paid_llm,'paid_llm_opt_in_required')
    begin(progress,'database_preflight')
    db=Database(load_settings());repo=Repository(db)
    try:
        checked=check_ids(repo,a.report_id,a.missing_id);save('report_check.json',checked)
        progress['report_id']=a.report_id;progress['eligible']=checked['eligible'];progress['missing_id_confirmed']=checked['missing_id_confirmed']
        require(checked['eligible'] and checked['missing_id_confirmed'],'report_ids')
        require(bool(repo.search_by_title(a.keyword,None,5)['rows']),'keyword_no_match')
        cases=scenarios(a.report_id,a.keyword,a.missing_id)[:7]
        with httpx.Client(base_url='http://127.0.0.1:8000',timeout=a.http_timeout,trust_env=False) as client:
            begin(progress,'server_openapi',endpoint='/openapi.json')
            spec=client.get('/openapi.json');expect_http(spec,200,'openapi')
            title=spec.json()['info']['title']
            require(title in ('Day32 Report Agent Service','Day33 Report Agent Service'),'wrong_server')
            require('/api/v1/agent/ask' in spec.json()['paths'] and '/api/v1/rag/ask' in spec.json()['paths'],'api_routes')
            begin(progress,'server_health',endpoint='/health')
            h=client.get('/health');expect_http(h,200,'health_failed')
            health=h.json();save('health.json',health)
            # Baseline은 AI 코딩 전 실제 기존 서비스 검증.
            if a.lab==1:
                begin(progress,'database_baseline')
                before=OUTPUT/'db_before.json'
                if not before.exists():save('db_before.json',repo.snapshot())
                else:require(json.loads(before.read_text(encoding='utf-8'))==repo.snapshot(),'baseline_changed_use_fresh_project')
                result=[]
                for cid,q,needed in (cases[1],cases[4]):
                    begin(progress,'baseline_agent_http',cid,needed,'/api/v1/agent/ask')
                    res=client.post('/api/v1/agent/ask',json={'question':q,'category_code':None})
                    expect_http(res,200,'baseline_http');raw=res.json();check_response_error(raw)
                    progress['response']=response_summary(raw);save(f'baseline_{cid}.json',raw)
                    progress['phase']='baseline_db_comparison'
                    out=validate_live(raw,needed,a.report_id,repo,a.keyword)
                    result.append({'case':cid,'request_id':out.request_id,'status':out.status})
                if a.level!='01_basic':result.append({'case':'Direct RAG',**direct(client,a.report_id,progress)})
                return {'mode':'live_http_baseline','status':'passed','results':result}
            # 실제 UI에서 요청한 응답만 검증. 자동으로 LLM을 재호출하지 않는다.
            # 이전 서버/다른 프로젝트가 현재 파일 대신 제공되는 상황을 차단한다.
            begin(progress,'served_ui')
            check_served_ui(client)
            wanted={'T05'} if a.lab==4 else ({'T01','T05'} if a.level=='01_basic' else {'T01','T05','T06','T07'}) if a.lab==7 else {c[0] for c in cases}
            result=[capture(cid,repo,a.report_id,a.keyword,needed,q,progress) for cid,q,needed in cases if cid in wanted]
            begin(progress,'capture_unique_requests')
            ids=[x['request_id'] for x in result];require(len(ids)==len(set(ids)),'duplicate_capture')
            if a.lab==8:
                result.append({'case':'Direct RAG regression',**direct(client,a.report_id,progress)})
                begin(progress,'invalid_input_regression',endpoint='/api/v1/agent/ask')
                bad=client.post('/api/v1/agent/ask',json={'question':''});expect_http(bad,422,'invalid_http')
                begin(progress,'database_snapshot_comparison')
                require((OUTPUT/'db_before.json').is_file(),'missing_db_baseline')
                before=json.loads((OUTPUT/'db_before.json').read_text(encoding='utf-8'));after=repo.snapshot();save('db_after.json',after)
                require(before==after,'db_changed_or_external_update')
                result.append({'case':'DB snapshot','equal':True})
            return {'mode':'live_capture_verification','status':'passed','results':result,
                    'note':'API 캡처·DB 대조 통과. 실제 UI 표시·Network 요청과 캡처 출처는 사람이 별도 확인.'}
    finally:db.close()


def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('lab',type=int,choices=[1,4,7,8]);p.add_argument('--allow-paid-llm',action='store_true');p.add_argument('--report-id',type=int,default=63);p.add_argument('--missing-id',type=int,default=999999);p.add_argument('--keyword',default='RAG');p.add_argument('--http-timeout',type=float,default=180)
    a=p.parse_args(argv)
    progress={'phase':'level_configuration'}
    try:
        a.level=json.loads((ROOT/'docs/level.json').read_text(encoding='utf-8'))['level']
        result=execute(a,progress)
    except Exception as exc:result={'mode':'live_verification','status':'failed',**failure(exc,lab=a.lab,**progress)}
    save(f'lab_{a.lab:02d}_live.json',result);print(result['mode'],result['status'])
    if result['status']!='passed':print_failure(result)
    return int(result['status']!='passed')
if __name__=='__main__':raise SystemExit(main())
