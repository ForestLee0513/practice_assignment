# Advanced · 수강생용

교시 폴더에서 터미널을 열었다면 `cd ..`로 `03_advanced`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

과제 번호를 검색하고 BEGIN과 END 사이의 `raise NotImplementedError(...)` 한 줄을 지우세요. 같은 들여쓰기로 필요한 코드를 작성합니다. 두 경계 주석은 남기고 저장하세요.

## 2교시 · 공개 API 요청과 응답 검증

강의 19~28쪽 · 실습 30분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | AT01 | `common/utils/http_policy.py` | 일시적인 응답만 재시도 대상으로 구분하기 |
| 필수 | AW01 | `02_api_collection/02_weather.py` | 날씨 요청을 공통 재시도 함수에 맡기기 |
| 필수 | AW02 | `02_api_collection/02_weather.py` | 같은 시각의 기온과 강수량 배열 준비하기 |
| 필수 | AU01 | `02_api_collection/02_api_collection.py` | 지진 요청을 공통 재시도 함수에 맡기기 |
| 필수 | AU02 | `02_api_collection/02_api_collection.py` | 지진 이벤트 목록을 다음 반복문에 연결하기 |
| 선택 | AG01 | `02_api_collection/02_geocoding.py` | 도시 검색 결과를 네 열로 정리하기 |
| 선택 | AP01 | `02_api_collection/02_pagination.py` | 페이지별 조회 조건을 독립적으로 만들기 |
| 선택 | AP02 | `02_api_collection/02_pagination.py` | 페이지 경계에서 중복된 미리보기 행 제거하기 |

**공통 폴더**　AT01을 먼저 작성하세요. 날씨와 지진이 같은 재시도 함수를 사용합니다.

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```powershell
python check.py 2
```

먼저 위의 모의 검사를 마친 뒤 아래에서 **한 가지 모드만** 고릅니다. 4교시 reuse는 소스별로 가장 최근의 개별 실행을 읽습니다. 실제 수집 후 offline을 실행하면 최신 포인터가 미실행 기록을 가리킵니다. 기존 원천 파일은 보존됩니다.

**live**　출처·사용 조건과 조직의 접근 허용 범위를 확인한 경우에만 각각 한 번 실행하세요.

```powershell
python 02_api_collection/02_weather.py --mode live
python 02_api_collection/02_api_collection.py --mode live
```

**snapshot**　강사가 제공한 실제 캡처와 해당 메타데이터가 있을 때만 실행하세요. 기본 ZIP에는 API 캡처가 없습니다.

```powershell
python 02_api_collection/02_weather.py --mode snapshot
python 02_api_collection/02_api_collection.py --mode snapshot
```

**offline**　외부 접속과 실제 캡처를 모두 쓸 수 없을 때 미실행 기록을 남깁니다.

```powershell
python 02_api_collection/02_weather.py --mode offline
python 02_api_collection/02_api_collection.py --mode offline
```

서울 하루 예보는 24개 시간행이 목표입니다. 지진 조회는 2014년 1월 1~2일 UTC 구간에서 규모 4 이상, 최대 10건입니다. HTTP 204의 건수는 0, 실패와 미실행의 건수는 미확인입니다.

`data/raw/api/`의 개별 실행 폴더에서 collection_record.json을 확인하세요. HTTP 200 응답은 raw 아래 weather_raw.json 또는 api_raw.json으로 저장됩니다. `02_api_collection/outputs/individual/`에 최신 기록을 가리키는 파일이 생깁니다.

개별 요청으로 정상 해석한 JSON은 미리보기 CSV도 생성합니다. 정상 응답을 확보했다면 `python 02_api_collection/preview_csv.py weather` 또는 `python 02_api_collection/preview_csv.py usgs`로 미리보기를 따로 만들 수 있습니다.

### 선택 실습과 제공 예제

```powershell
python check.py 2 --extra
```

아래 선택 명령은 해당 출처에 대한 이용 조건을 확인한 뒤에만 실행합니다.

- `python 02_api_collection/02_geocoding.py --mode live` : 도시명으로 좌표 조회 (1회).
- `python 02_api_collection/02_pagination.py --mode live` : NYC 311 최대 2페이지, 원천 페이지와 결합 CSV 분리. 외부 접근이 안 되면 `--mode offline`로 미실행 기록.
- SEC 선택: PowerShell에서 `$env:SEC_CONTACT_EMAIL="본인 연락처"` 후 `python 02_api_collection/02_sec.py --mode live`. 재공시된 값은 기간별 중복 가능.
- NAVER 선택: `$env:NAVER_CLIENT_ID="발급값"`, `$env:NAVER_CLIENT_SECRET="발급값"` 후 `python 02_api_collection/optional/02_naver_local.py`. 검색결과 저장/캡처/학습 금지, 실제 서비스 이용조건 준수.

[전체 순서와 제출 문서](../README.md)
