"""강사용 참조 UI 전용 브라우저 검사. 학생 UI의 DOM/레이아웃을 강제하지 않는다.
선택: Playwright + Chromium. 실제 GPU·DB·LLM 호출 없음.
"""
import argparse,json,threading
import httpx
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from tools.fixture_server import FixtureServer,CASES
from tools.common import ROOT,save

def run(chromium=None, bridged=False):
    rows=[]
    with FixtureServer(('127.0.0.1',0),delay=.18) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(headless=True,executable_path=chromium,args=['--no-sandbox'])
                context=browser.new_context();page=context.new_page();errors=[];dialogs=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('dialog',lambda d:(dialogs.append(d.message),d.dismiss()))
                client=httpx.Client(base_url=base,timeout=5,trust_env=False)
                if bridged:
                    # Localhost 접근이 제한된 QA 환경. 브라우저 JS는 그대로 실행하되 fetch 전송을 Python HTTP로 연결한다.
                    # network/bodyfail은 실제 Fixture 서버의 TransportError를 대응하는 브라우저 실패로 주입한다.
                    def request_http(url,opts):
                        if url!='/api/v1/agent/ask':return {'kind':'network'}
                        with server.lock:cid=server.case
                        try:
                            r=client.post(url,content=opts.get('body',''),headers=opts.get('headers',{}))
                            return {'kind':'response','http':r.status_code,'body':r.text,'content_type':r.headers.get('Content-Type','')}
                        except httpx.TransportError:return {'kind':'bodyfail' if cid=='bodyfail' else 'network'}
                    page.expose_function('d33Transport',request_http)
                    css=(ROOT/'app/static/styles.css').read_text(encoding='utf-8');js=(ROOT/'app/static/app.js').read_text(encoding='utf-8')
                    source=(ROOT/'app/static/index.html').read_text(encoding='utf-8')
                    source=source.replace('<link rel="stylesheet" href="/static/styles.css">','<style>'+css+'</style>').replace('<script src="/static/app.js" defer></script>','')
                    shim="""<script>window.fetch=async (url,opts)=>{const r=await window.d33Transport(url,opts);if(r.kind==='network')throw new TypeError('fixture network');if(r.kind==='bodyfail')return {ok:true,status:200,json:async()=>{throw new TypeError('fixture body')}};return new Response(r.body,{status:r.http,headers:{'Content-Type':r.content_type}})};</script>"""
                    page.set_content(source.replace('</body>',shim+'<script>'+js+'</script></body>'))
                else:
                    context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
                    page.goto(base+'/')
                expect(page.locator('#send')).to_be_enabled()
                expected_error={'invalid':'HTTP 422','timeout':'HTTP 504','network':'HTTP 응답을 받지 못했습니다','badjson':'올바른 JSON','db503':'HTTP 503','citation500':'HTTP 500','bigint':'정수 값','badshape':'응답 형식','bodyfail':'응답 Body','httphtml':'HTTP 503'}
                for cid,c in CASES.items():
                    # 이전 정상 응답을 남긴 채 다음 사례를 검사해 stale UI도 확인한다.
                    client.post('/__select',json={'case':cid})
                    page.locator('#question').fill(c['question']);page.locator('#category').select_option(c.get('category_code') or '');page.locator('#send').click()
                    expect(page.locator('#send')).to_be_enabled(timeout=8000)
                    if cid in expected_error:
                        expect(page.locator('#notice')).to_have_attribute('data-state','error');expect(page.locator('#notice')).to_contain_text(expected_error[cid]);expect(page.locator('#result')).to_be_hidden()
                        assert page.locator('#answer').inner_text()==''
                    else:
                        d=c['data'];expect(page.locator('#notice')).to_have_attribute('data-state',d['status']);expect(page.locator('#result')).to_be_visible()
                        expect(page.locator('#answer')).to_have_text(d['answer']);expect(page.locator('#meta')).to_contain_text(d['request_id'])
                        # 참조 DOM의 셀별 값까지 비교한다. 다른 학생 UI에는 이 selector를 강제하지 않는다.
                        def cells(parent):
                            return parent.locator('tbody tr').evaluate_all('(rows) => rows.map(r => Array.from(r.cells, c => c.textContent))')
                        assert cells(page.locator('#trace'))==[[t['tool'],t['status'],t['tool_call_id']] for t in d['tool_trace']]
                        assert cells(page.locator('#sources'))==[[t['source_id'],t['title'],t['category_code'],str(t['revision'])] for t in d['sources']]
                        sections=page.locator('#tool-results .tool-result')
                        assert sections.count()==len(d['tool_results'])
                        for i,item in enumerate(d['tool_results']):
                            section=sections.nth(i);data=item['data'];tool=item['tool']
                            expect(section).to_contain_text(item['tool_call_id'])
                            expect(section).to_contain_text(tool+' · '+data['status'])
                            if data['status']!='found':
                                expect(section).to_contain_text('조회 결과 없음');continue
                            if tool=='count_reports_by_category':
                                assert cells(section)==[[r['category_code'],str(r['report_count'])] for r in data['rows']]
                            elif tool=='lookup_status':
                                assert cells(section)==[[str(data['report_id']),data['category_code'],data['index_status'],str(data['revision']),str(data['embedding_fresh']).lower()]]
                            elif tool=='search_by_title':
                                assert cells(section)==[[str(r['report_id']),r['title'],r['category_code']] for r in data['rows']]
                            elif tool=='get_report_detail':
                                row=data['row'];assert section.locator('p.multiline').text_content()==row['content_preview']
                                expect(section).to_contain_text(str(row['report_id'])+' · '+row['title'])
                                expect(section).to_contain_text(row['category_code']+' · Revision '+str(row['revision']))
                                expect(section).to_contain_text('3,000자 제한으로 잘림' if row['truncated'] else '길이 제한에 의한 잘림 없음')
                        if cid=='falseflag':expect(page.locator('#tool-results')).to_contain_text('false')
                        if cid=='truncated':expect(page.locator('#tool-results')).to_contain_text('3,000자 제한으로 잘림')
                        if cid=='xss':
                            expect(page.locator('#tool-results')).to_contain_text('<img src=x onerror="alert(1)">');assert page.locator('#tool-results img').count()==0
                    last=client.get('/__last').json();assert last['calls']==1 and last['last']['payload_matches'],last
                    expect(page.locator('#question')).to_be_enabled();expect(page.locator('#category')).to_be_enabled()
                    rows.append({'case':cid,'status':'passed'})
                # 지연 중 재제출 이벤트를 발생시켜 중복 POST가 발생하지 않는지 확인.
                with server.lock:server.delay=.8
                client.post('/__select',json={'case':'count'});page.locator('#question').fill(CASES['count']['question']);page.locator('#category').select_option('')
                # Observe synchronously before the bridge callback can resolve.
                assert page.evaluate("() => {const f=document.getElementById('ask-form'); const submit=()=>f.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true})); submit();const locked=document.getElementById('send').disabled;submit();return locked;}")
                expect(page.locator('#send')).to_be_enabled(timeout=8000)
                assert client.get('/__last').json()['calls']==1
                # 로컬 짧은 질문은 HTTP 요청 자체를 발생시키지 않는다.
                client.post('/__select',json={'case':'count'});page.locator('#question').fill('x');page.locator('#send').click()
                expect(page.locator('#notice')).to_have_attribute('data-state','error');expect(page.locator('#result')).to_be_hidden()
                assert client.get('/__last').json()['calls']==0
                expect(page.locator('#send')).to_be_enabled()
                rows.append({'case':'local_validation','status':'passed'})
                assert not errors and not dialogs,(errors,dialogs)
                rows.append({'case':'duplicate_submit','status':'passed'});browser.close();client.close()
        finally:server.shutdown();thread.join()
    return {'mode':'reference_ui_browser_bridge' if bridged else 'reference_ui_fixture_http','status':'passed','results':rows}

def main():
    p=argparse.ArgumentParser();p.add_argument('--chromium');p.add_argument('--bridged',action='store_true',help='제한된 QA 환경 전용: 실제 UI JS + Python HTTP bridge');a=p.parse_args();r=run(a.chromium,a.bridged);save('reference_browser.json',r);print(len(r['results']),'checks passed')
if __name__=='__main__':main()
