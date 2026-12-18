"""기존 파일 수집 함수의 진입점."""

from importlib import import_module
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

collect_file = import_module("05_collection_pipeline.collector").collect_file
