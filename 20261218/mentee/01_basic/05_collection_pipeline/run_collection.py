"""실습 05 · Data Collection Pipeline (강의 58~66쪽). API + Web + File."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse
from uuid import uuid4
from common.support import PIPELINE_OUTPUT as OUTPUT, write_json, write_csv, utc
from importlib import import_module

collector = import_module("05_collection_pipeline.collector")
collect_api, collect_web, collect_file = (
    collector.collect_api,
    collector.collect_web,
    collector.collect_file,
)


def run(mode="reuse", html=None, dataset_id=None, html_id=None):
    folder = OUTPUT / str(uuid4())
    folder.mkdir(parents=True)
    records = []
    # BEGIN 20261218-B-05-02
    for name in ("weather", "usgs"):
        records.append(collect_api(name, OUTPUT, mode))
    # END 20261218-B-05-02
    records.append(collect_web(OUTPUT, html, html_id))
    records.append(collect_file(OUTPUT, dataset_id))

    columns = [
        "source", "mode", "status", "count", "source_url", "raw_path", "sha256",
        "error_type", "request_id", "metadata_path",
    ]
    write_csv(
        folder / "catalog_evidence.csv",
        columns,
        [[row.get(key) for key in columns] for row in records],
    )
    states = [r["status"] for r in records]
    summary = (
        "success"
        if all(s in ("success", "empty") for s in states)
        else "partial"
        if any(s in ("success", "empty") for s in states)
        else "incomplete"
    )
    write_json(
        folder / "run_summary.json",
        {
            "run_id": folder.name,
            "mode": mode,
            "status": summary,
            "states": states,
            "finished_at": utc(),
        },
    )
    # BEGIN 20261218-B-05-03
    write_json(folder / "collection_manifest.json", records)
    # END 20261218-B-05-03
    print("Run ID:", folder.name, "상태:", summary)
    for r in records:
        print(r["source"], r["request_id"], r["status"], r.get("count"), r.get("error_type", ""))
    print(
        "결과보고서:",
        folder / "collection_manifest.json",
        "를 근거로 reports/collection_report.md 작성",
    )
    return folder, records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=["reuse", "live", "snapshot", "offline"], default="reuse")
    p.add_argument("--html", choices=["provided", "usgs", "own"], help="HTML 소스 선택 (기본값은 web/config.json)")
    p.add_argument("--dataset-id", help="직접 등록한 파일 ID")
    p.add_argument("--html-id", help="직접 등록한 HTML ID")
    args = p.parse_args()
    _, rows = run(args.mode, args.html, args.dataset_id, args.html_id)
    return int(any(r["status"] == "failed" for r in rows))


if __name__ == "__main__":
    from common.progress import require

    require("20261218-B-04-01", "20261218-B-04-02", "20261218-B-05-01", "20261218-B-05-02", "20261218-B-05-03")
    if any(a in ("live", "snapshot", "--mode=live", "--mode=snapshot") for a in sys.argv):
        require("20261218-B-03-03", "20261218-B-03-04", "20261218-B-03-01", "20261218-B-03-02")
    raise SystemExit(main())
