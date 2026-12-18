"""로컬 GeoJSON 구조 확인."""

import json
from pathlib import Path

from common.support import read_json

CONFIG = read_json(Path(__file__).with_name("config.json"))
GEOJSON_SUFFIXES = frozenset(CONFIG["suffixes"])


def inspect_geojson(content, encoding=None):
    data = json.loads(content.decode(encoding or CONFIG["encoding"]))
    if not isinstance(data, dict):
        raise ValueError("GeoJSON must be an object")

    kind = data.get("type")
    if kind == "FeatureCollection":
        features = data.get("features")
        if not isinstance(features, list) or any(
            not isinstance(feature, dict) or feature.get("type") != "Feature"
            for feature in features
        ):
            raise ValueError("Expected a list of GeoJSON Features")
        count, unit = len(features), "feature"
    elif kind == "Feature":
        count, unit = 1, "feature"
    elif kind in (
        "Point", "MultiPoint", "LineString", "MultiLineString", "Polygon",
        "MultiPolygon", "GeometryCollection",
    ):
        count, unit = 1, "geometry"
    else:
        raise ValueError("Invalid GeoJSON type")

    return {
        "format": "geojson",
        "geojson_type": kind,
        "bytes": len(content),
        "count": count,
        "count_unit": unit,
        "inspection_scope": "parsed_geojson",
    }
