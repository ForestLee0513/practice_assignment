"""선택 예제 · NAVER 지역 검색. 검색 응답은 저장하지 않습니다."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import os, requests


def main():
    if not (os.getenv("NAVER_CLIENT_ID") and os.getenv("NAVER_CLIENT_SECRET")):
        print("발급받은 NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 환경변수가 필요합니다.")
        return 1
    try:
        r = requests.get(
            "https://openapi.naver.com/v1/search/local.json",
            params={"query": "서울 도서관", "display": 5, "start": 1},
            headers={
                "X-Naver-Client-Id": os.environ["NAVER_CLIENT_ID"],
                "X-Naver-Client-Secret": os.environ["NAVER_CLIENT_SECRET"],
            },
            timeout=(5, 20),
            allow_redirects=False,
        )
        r.raise_for_status()
        data = r.json()
        items = data["items"]
        if not isinstance(items, list):
            raise ValueError("Invalid items")
        print("NAVER 지역 검색 · 반환 건수:", len(items))
        for item in items:
            print(item)
        print(
            "조회 후 종료. 파일 저장·캐싱·학습 변환·재배포 금지. 실제 서비스에는 BI/출처/링크 및 순서 등 조건 준수."
        )
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        print("조회 실패:", type(e).__name__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
