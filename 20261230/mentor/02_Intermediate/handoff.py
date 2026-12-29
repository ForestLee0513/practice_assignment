"""다른 팀이 준 같은 수업 규격의 전력 모델 한 개를 검사합니다. 파이썬 코드를 교환하지 않습니다."""
from pathlib import Path
import argparse,hashlib,json,math,shutil
from ai_core import Core, samples, KINDS, ROOT
from lab import require,save_result
from sequence import FEATURES, N, result_dir
from datetime import datetime, timezone
import torch

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def export(folder,source,kind):
    if not (source / "scores.json").is_file():
        raise SystemExit(f"{source}/scores.json이 없습니다. 학습 폴더를 --source로 지정하세요.")
    scores = json.loads((source / "scores.json").read_text("utf8"))
    name=kind or scores["winner"]
    if name not in KINDS:raise ValueError("모델 이름 확인")
    path=source/(name+".pt")
    if not path.is_file() or sha(path) != scores["files"].get(path.name):
        raise SystemExit("선택한 후보의 가중치와 학습 기록을 대조하세요.")
    model=Core(kind=name,folder=source)
    query=samples()[2]
    ref=model.invoke(query)
    if folder.exists():raise FileExistsError("기존 파일을 보호합니다. 새 --folder 이름을 지정하세요.")
    folder.mkdir(parents=True)
    target=folder/path.name
    shutil.copyfile(path,target)
    if sha(target) != scores["files"][path.name]:
        raise ValueError("복사한 파일이 원본과 다릅니다. 새 폴더에 다시 내보내세요.")
    meta=dict(model=name,sha256=sha(target),window=N,features=FEATURES,unit="GWh",
              selected=scores["winner"], data_sha256=scores["data_sha256"],
              input=query.model_dump(mode="json"),expected=ref)
    (folder/"manifest.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),"utf8")
    print("전달할 폴더",folder,"· SHA-256",meta["sha256"])

def receive(folder):
    from ai_core import Power
    manifest = folder / "manifest.json"
    if not manifest.is_file() or manifest.is_symlink():
        raise SystemExit(f"{folder} 폴더에 전달받은 manifest.json과 가중치를 나란히 두세요.")
    meta=json.loads(manifest.read_text("utf8"))
    name=meta["model"]
    if name not in KINDS:raise ValueError("지원하지 않는 모델")
    path=folder/(name+".pt")
    if meta.get("data_sha256") and meta["data_sha256"] != sha(ROOT / "power.csv"):
        raise ValueError("두 팀의 전력 자료가 다릅니다. 같은 수업 자료인지 확인하세요.")
    if not path.is_file() or path.is_symlink() or sha(path)!=meta["sha256"]:
        raise ValueError("파일 손상 또는 버전 불일치. 전달자와 원본을 대조하세요.")
    if (meta["window"],meta["features"],meta["unit"])!=(N,FEATURES,"GWh"):
        raise ValueError("입력 길이, 특성 순서, 단위를 확인하세요.")
    query=Power.model_validate(meta["input"])
    if query!=samples()[2]:raise ValueError("공통 검증 입력과 다릅니다.")
    original=Core()
    before=original.invoke(query)
    from model_slot import forecast
    active=original
    candidate=Core(kind=name,folder=folder)
    # 호출자에게는 같은 요청을 넘기고 모델 객체만 바꿉니다. 예외가 나도 원본을 다시 연결합니다.
    try:
        active=candidate
        observed=forecast(active,query)
    finally:
        active=original
    ref=meta["expected"]
    for key in ("date","task","unit"):
        if not (observed[key]==ref[key]==before[key]):raise ValueError(key+" 불일치")
    if not (observed["model"]==name==ref["model"] and math.isclose(observed["value"],ref["value"],rel_tol=1e-5,abs_tol=.01)):
        raise ValueError("기준 응답과 다릅니다. 전달 모델과 실행 환경을 대조하세요.")
    after=forecast(active,query)
    if before!=after:raise ValueError("원복 실패")
    # 자기 점검과 동료 교환 결과를 모두 보관합니다. 공유 폴더에는 두 파일만 남깁니다.
    now = datetime.now(timezone.utc)
    record = dict(before=before, received=observed, restored=after, sha256=meta["sha256"],
                  folder=folder.name, checked_at=now.isoformat(), expected=ref,
                  difference=abs(observed["value"] - ref["value"]), restored_ok=(before == after))
    directory = ROOT / "outputs" / "handoff_history"
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / now.strftime("%Y%m%dT%H%M%S_%fZ.json")
    with archive.open("x", encoding="utf8") as dest:
        json.dump(record, dest, ensure_ascii=False, indent=2, allow_nan=False)
    save_result("handoff", record)
    print("교차 검증 PASS", record)
    print("검증 이력", archive)

if __name__=="__main__":
    require(8)
    torch.set_num_threads(2)
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["export","verify"])
    p.add_argument("--source", type=Path, help="내보낼 학습 폴더. 기본 POWER_DIR 또는 run4")
    p.add_argument("--model",choices=KINDS)
    p.add_argument("--folder",type=Path,default=ROOT/"outputs"/"share")
    arg=p.parse_args()
    if arg.action=="export":export(arg.folder,result_dir(arg.source),arg.model)
    else:receive(arg.folder)
