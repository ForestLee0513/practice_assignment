"""제공 원천 및 등록 파일 수집."""

import csv
from pathlib import Path
from common.support import sample, write_bytes, digest, utc, write_json, read_json
from ..geojson.collector import GEOJSON_SUFFIXES, inspect_geojson

CONFIG = read_json(Path(__file__).with_name("config.json"))


def collect_file(run_dir, dataset_id=None):
    if dataset_id:
        from common.own_data import load_own, inspect_registered

        row = {
            "source": "file",
            "dataset_id": dataset_id,
            "mode": "registered_file",
            "status": "failed",
            "count": None,
            "started_at": utc(),
        }
        try:
            path, meta = load_own(dataset_id)
            content = path.read_bytes()
            dest = run_dir / "raw" / ("own_" + path.name)
            write_bytes(dest, content)
            row.update(
                source_url=meta["source_url"],
                license=meta["license"],
                raw_path=dest.relative_to(run_dir).as_posix(),
                sha256=digest(content),
                bytes=len(content),
                source_acquired_at=meta["acquired_at"],
            )
            if path.suffix.lower() in GEOJSON_SUFFIXES:
                result = inspect_geojson(content, meta.get("encoding"))
            else:
                result = inspect_registered(path, meta)
            row.update(
                status="success" if result["count"] else "empty",
                count=result["count"],
                count_unit=result["count_unit"],
                inspection_scope=result["inspection_scope"],
            )
            preview = run_dir / "file_inspection.json"
            write_json(preview, result)
            row["preview_path"] = preview.relative_to(run_dir).as_posix()
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            IndexError,
            ImportError,
            SyntaxError,
        ) as exc:
            row.update(status="failed", count=None, error_type=type(exc).__name__)
        row["finished_at"] = utc()
        return row

    row = {
        "source": "iris",
        "mode": "provided_file",
        "started_at": utc(),
        "status": "failed",
        "count": None,
        "target": CONFIG["target"],
    }
    try:
        path, meta = sample(CONFIG["sample_id"])
        content = path.read_bytes()
        dest = run_dir / "raw" / CONFIG["raw_filename"]
        write_bytes(dest, content)
        row.update(
            source_url=meta["source_url"],
            license=meta["license"],
            raw_path=dest.relative_to(run_dir).as_posix(),
            sha256=digest(content),
            bytes=len(content),
            source_acquired_at=None,
        )
        records = list(csv.reader(
            content.decode(CONFIG["encoding"]).splitlines(), delimiter=CONFIG["delimiter"]
        ))
        header = records[0]
        rows = records[1:]
        if int(header[0]) != len(rows) or any(len(r) != CONFIG["columns"] for r in rows):
            raise ValueError("Iris schema mismatch")
        row.update(
            status="success",
            count=len(rows),
            missing_cells=sum(v == "" for r in rows for v in r),
            duplicate_rows=len(rows) - len(set(map(tuple, rows))),
        )
        print("Iris 원천", len(rows), "행; 중복 후보", row["duplicate_rows"])
    except (OSError, ValueError, IndexError, KeyError) as exc:
        row["error_type"] = type(exc).__name__
    row["finished_at"] = utc()
    return row
