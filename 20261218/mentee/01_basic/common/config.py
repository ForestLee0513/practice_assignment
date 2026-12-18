from common.support import ROOT, read_json
from common.api_settings import email_ok, setting

_COLLECT = ROOT / "05_collection_pipeline" / "collect"

SPECS = {
    "weather": read_json(_COLLECT / "weather" / "config.json"),
    "usgs": read_json(_COLLECT / "usgs" / "config.json"),
    "geo": {
        "url": "https://geocoding-api.open-meteo.com/v1/search",
        "params": {"name": "Seoul", "count": 5, "language": "ko", "countryCode": "KR"},
        "file": "geocoding_raw.json",
        "target": 5,
        "license": "Open-Meteo / GeoNames attribution",
    },
    "soda": {
        "url": "https://data.cityofnewyork.us/resource/erm2-nwe9.json",
        "params": {
            "$select": "unique_key,created_date,complaint_type,agency,borough",
            "$where": "created_date >= '2025-01-01T00:00:00' AND created_date < '2025-01-02T00:00:00'",
            "$order": "created_date ASC, unique_key ASC",
            "$limit": 10,
            "$offset": 0,
        },
        "file": "nyc311_raw.json",
        "target": 10,
        "license": "NYC Open Data terms; check use and attribution",
    },
    "sec": {
        "url": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json",
        "params": {},
        "file": "companyfacts_raw.json",
        "target": None,
        "license": "SEC EDGAR Fair Access; review filing reuse",
    },
}
TIMEOUT = (5, 20)


def headers_for(name):
    headers = {"User-Agent": "ClassDataCollection/1.0"}
    # 선택 API에 필요한 값만 읽습니다. 실제 요청 헤더는 출력하지 마세요.
    if name == "soda":
        token = setting("SOCRATA_APP_TOKEN")
        if token:
            headers["X-App-Token"] = token
    if name == "sec":
        contact = setting("SEC_CONTACT_EMAIL")
        if not email_ok(contact):
            raise ValueError("SEC 실시간 조회는 .env의 SEC_CONTACT_EMAIL을 확인하세요.")
        headers["User-Agent"] = "DataCollectionLab " + contact
    return headers
