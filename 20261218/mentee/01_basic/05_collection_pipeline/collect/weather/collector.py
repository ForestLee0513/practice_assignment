"""Open-Meteo 예보 요청과 응답 해석."""

from importlib import import_module

_weather = import_module("03_api_collection.03_weather")
fetch, parse = _weather.fetch, _weather.parse
