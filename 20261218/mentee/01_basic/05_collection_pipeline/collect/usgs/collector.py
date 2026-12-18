"""USGS 지진 관측 요청과 GeoJSON 응답 해석."""

from importlib import import_module

_usgs = import_module("03_api_collection.03_api_collection")
fetch, parse = _usgs.fetch, _usgs.parse
