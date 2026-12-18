"""05번 실습의 HTML 소스 설정과 수집."""

from importlib import import_module
from pathlib import Path

from common.support import read_json

_web = import_module("04_web_collection.04_web_scraping")
CONFIG = read_json(Path(__file__).with_name("config.json"))


def collect_web(run_dir, choice=None, html_id=None):
    return _web.collect_web(
        run_dir,
        CONFIG["default_choice"] if choice is None else choice,
        html_id,
        provided_sample_id=CONFIG["provided_sample_id"],
        usgs_docs_url=CONFIG["usgs_docs_url"],
        max_links=CONFIG["max_links"],
    )
