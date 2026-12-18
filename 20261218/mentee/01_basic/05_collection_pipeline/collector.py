"""실습 05 · 소스별 수집 요청과 결과 저장."""

import sys
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))

from common.api_core import collect_api as execute_api
from common.support import replay, safe_relative, write_json

weather = import_module("05_collection_pipeline.collect.weather.collector")
usgs = import_module("05_collection_pipeline.collect.usgs.collector")
web = import_module("05_collection_pipeline.collect.web.collector")
local_file = import_module("05_collection_pipeline.collect.local_file.collector")


def store_request(output, collect, *args):
    request_id = str(uuid4())
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output, prefix=".request-") as tmp:
        work = Path(tmp)
        artifacts = work / request_id
        artifacts.mkdir()
        row = collect(work, *args)
        row["request_id"] = request_id
        row["metadata_path"] = f"{request_id}/metadata.json"
        for key in ("raw_path", "preview_path"):
            if row.get(key):
                source = safe_relative(work, row[key])
                source.rename(artifacts / source.name)
                row[key] = f"{request_id}/{source.name}"
        write_json(artifacts / "metadata.json", row)
        artifacts.rename(output / request_id)
    return row


def collect_api(name, output, mode):
    if mode == "reuse":
        return store_request(output, lambda folder: replay(name, folder))
    module = {"weather": weather, "usgs": usgs}[name]

    def collect(folder):
        # BEGIN 20261218-B-05-01
        return execute_api(name, folder, mode, module.fetch, module.parse, preview=True)
        # END 20261218-B-05-01

    return store_request(output, collect)


def collect_web(output, choice=None, html_id=None):
    return store_request(output, web.collect_web, choice, html_id)


def collect_file(output, dataset_id=None):
    return store_request(output, local_file.collect_file, dataset_id)
