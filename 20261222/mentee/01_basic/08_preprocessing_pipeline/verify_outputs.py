"""최종 결과의 원천·산출물 해시 및 선행 단계 증빙을 대조합니다."""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *

def verify_practice(out, manifest, raw):
    from practice_pipeline import FLOW, inspect_sources, verify_sources

    if manifest['flow'] != FLOW or file_hashes(out, ('preprocessing_manifest.json',)) != manifest['outputs']:
        raise ValueError('파이프라인 단계 또는 최종 산출물 변경 감지')
    inventory = read_json(out / 'source_inventory.json')
    current_inventory, _ = inspect_sources(raw)
    if current_inventory != inventory:
        raise ValueError('원천 또는 형식 분류 변경 감지')
    verify_sources(raw, inventory)
    quality = read_json(out / 'quality_report.json')
    documents = read_jsonl(out / 'documents.jsonl')
    chunks = read_jsonl(out / 'chunks.jsonl')
    images = read_json(out / 'image_manifest.json')
    cfg = manifest['config']
    if (quality != manifest['quality'] or quality['status'] != 'review_required'
            or quality['errors'] or quality['training_approved'] is not False
            or (len(documents), len(chunks), len(images)) != (
                quality['document_records'], quality['chunks'], quality['images'])
            or load_stage(7).validate_chunks(documents, chunks, cfg['chunk_size'], cfg['overlap'])):
        raise ValueError('품질 또는 원문 추적 검증 오류')
    return {'status': 'verified_review_required', 'documents': len(documents),
            'chunks': len(chunks), 'images': len(images), 'production_approved': False}


def verify(out, raw=None):
    from common.course_checks import require_code, require_review, code_signature, check_ocr
    out=Path(out).resolve();m=read_json(out/'preprocessing_manifest.json')
    if m.get('profile') == 'practice_data':
        from practice_pipeline import DEFAULT_RAW
        return verify_practice(out, m, Path(raw or DEFAULT_RAW).resolve())
    require_code()
    if m['status']!='review_required' or m['errors']:raise ValueError('실패한 실행 또는 알 수 없는 상태')
    if {k:v for k,v in file_hashes(out,('preprocessing_manifest.json',)).items() if not k.startswith('stages/')}!=m['outputs']:raise ValueError('최종 산출물 변조/누락')
    ctx=context()
    # 카탈로그·자율 원천의 해시와 상대 경로를 다시 계산합니다. 실행자의 절대 경로는 전달하지 않습니다.
    if m['sources'] != source_records(ctx):raise ValueError('원천 또는 경로 변경 감지')
    assert_raw(ctx)
    require_review(ctx)
    if m.get('practice_code_sha256') != code_signature():
        raise ValueError('과제 코드가 달라졌습니다. main.py를 다시 실행하세요.')
    if set(m['stages']) != set('1234567'):
        raise ValueError('교시별 증빙이 누락됐습니다.')
    if ctx['fingerprint']!=m['fingerprint']:raise ValueError('현재 원천/설정과 실행 결과가 다릅니다. 재실행 필요')
    if label_hash(ctx)!=m['label_review_sha256']:raise ValueError('현재 검수표와 결과의 검수표 버전이 다릅니다. 재실행 필요')
    for k,s in m['stages'].items():
        p=safe_child(out,s['folder']);mf=p/'stage_manifest.json';stage=read_json(mf)
        if sha256(mf)!=s['manifest_sha256'] or file_hashes(p,('stage_manifest.json',))!=stage['outputs']:raise ValueError(f'{k}교시 증빙 변경')
    q=read_json(out/'quality_report.json')
    if q!=m['quality'] or q['errors'] or len(read_jsonl(out/'documents.jsonl'))!=q['document_records'] or len(read_jsonl(out/'chunks.jsonl'))!=q['chunks']:raise ValueError('품질/건수 불일치')
    check_ocr({"status": q.get("ocr_demo_status")})
    if q["status"] != "review_required" or q["training_approved"] is not False:
        raise ValueError("최종 검토 상태를 확인하세요.")
    return {'status':'verified_review_required','documents':q['document_records'],'chunks':q['chunks'],'images':q['images'],'production_approved':False}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',help='실행 폴더 경로(생략 시 최신 성공 실행)')
    p.add_argument('--raw',type=Path,help='실행에서 기본 경로를 바꾼 경우 동일한 원천 폴더')
    a=p.parse_args()
    try:
        parent=ROOT/FOLDERS[7]/'outputs';run=Path(a.run) if a.run else safe_child(parent,read_json(parent/'latest.json')['run']);print(json.dumps(verify(run,a.raw),ensure_ascii=False,indent=2))
    except FileNotFoundError as e:
        print(f'검증할 결과를 찾지 못했습니다. main.py를 먼저 실행하세요. {e}',file=sys.stderr)
        raise SystemExit(1)
    except Exception as e:print(f'검증 실패: {e}',file=sys.stderr);raise SystemExit(1)
