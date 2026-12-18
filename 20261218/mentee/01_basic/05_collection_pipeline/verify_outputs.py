"""실습 결과의 파일 존재, 경로, SHA-256, 상태 계약 검증. 문서 내용은 별도 검토."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
from pathlib import Path
import argparse
from uuid import UUID
from common.support import PIPELINE_OUTPUT as OUTPUT, read_json, digest, safe_relative


def verify_request(output, row, seen):
    request_id = row.get("request_id")
    try:
        parsed = UUID(request_id)
    except (ValueError, TypeError, AttributeError):
        return ["invalid request UUID"]
    if parsed.version != 4 or str(parsed) != request_id or request_id in seen:
        return ["invalid or duplicate request UUID"]
    seen.add(request_id)

    errors = []
    metadata = row.get("metadata_path")
    if metadata != f"{request_id}/metadata.json":
        errors.append("invalid metadata path")
    else:
        try:
            if read_json(safe_relative(output, metadata)) != row:
                errors.append("metadata differs from manifest")
        except (OSError, ValueError):
            errors.append("metadata missing/invalid")

    for key in ("raw_path", "preview_path"):
        if key in row and (
            not isinstance(row[key], str)
            or len(Path(row[key]).parts) != 2
            or Path(row[key]).parent.as_posix() != request_id
            or Path(row[key]).name in (".", "..", "metadata.json")
        ):
            errors.append(f"invalid {key}")
    return errors


def verify(folder):
    rows = read_json(folder / "collection_manifest.json")
    errors = []
    legacy = folder.name.startswith("collection_") and not any(
        "request_id" in row for row in rows
    )
    artifact_root = folder if legacy else folder.parent
    seen = set()
    if sorted(r.get("source") for r in rows) not in (
        ["iris", "usgs", "weather", "web"],
        ["file", "usgs", "weather", "web"],
    ):
        errors.append("source list mismatch")
    for r in rows:
        s = r.get("status")
        raw = r.get("raw_path")
        name = r.get("source")
        if not legacy:
            errors.extend(f"{name}: {error}" for error in verify_request(artifact_root, r, seen))
        if s not in ("success", "empty", "failed", "not_run"):
            errors.append(f"{name}: invalid status")
        if s == "success" and not raw:
            errors.append(f"{name}: missing raw path")
        if raw:
            try:
                p = safe_relative(artifact_root, raw)
                if digest(p.read_bytes()) != r.get("sha256"):
                    errors.append(f"{name}: hash mismatch")
            except (OSError, ValueError, TypeError):
                errors.append(f"{name}: raw missing/invalid")
        if s in ("success", "empty") and (type(r.get("count")) is not int or r["count"] < 0):
            errors.append(f"{name}: invalid count")
        if r.get("preview_path"):
            try:
                if not safe_relative(artifact_root, r["preview_path"]).is_file():
                    errors.append(f"{name}: preview missing")
            except (ValueError, TypeError):
                errors.append(f"{name}: preview path invalid")
        print(name, s, r.get("count"), raw or "-", r.get("error_type", ""))
    # 0건과 미확인을 구별하고 완료 표시가 실제 기록과 일치하는지 확인합니다.
    for row in rows:
        status = row.get("status")
        if status in ("not_run", "failed") and row.get("count") is not None:
            errors.append(f"{row.get('source')}: unknown count must be null")
        if status == "empty" and row.get("count") != 0:
            errors.append(f"{row.get('source')}: empty count must be zero")
    # 정상 미수집과 성공/실패를 동일한 값으로 치환하지 않습니다.
    print("구조/무결성:", "PASS" if not errors else "FAIL", errors)
    print("실제 API 수집 여부와 문서 품질은 위 상태 및 계획서로 별도 판정합니다.")
    return errors


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", nargs="?", type=Path)
    a = p.parse_args()
    if a.folder:
        folder = a.folder.resolve()
    else:
        manifests = list(OUTPUT.glob("*/collection_manifest.json"))
        if not manifests:
            manifests = list(OUTPUT.with_name("outputs").glob("collection_*/collection_manifest.json"))
        if not manifests:
            p.error("먼저 run_collection.py 실행")
        folder = max(manifests, key=lambda manifest: manifest.stat().st_mtime_ns).parent
    return int(bool(verify(folder)))


if __name__ == "__main__":
    raise SystemExit(main())
