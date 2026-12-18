# Basic · 수강생용

교시 폴더에서 Git Bash를 열었다면 `cd ..`로 `01_basic`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

과제 번호를 검색하면 구현 위치를 확인할 수 있습니다.

## 5교시 · 수집 통합과 결과 검증

강의 58~66쪽 · 실습 35분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-B-05-01 | `05_collection_pipeline/collector.py` | 소스별 요청과 해석 함수를 공통 수집기에 연결하기 |
| 필수 | 20261218-B-05-02 | `05_collection_pipeline/run_collection.py` | 날씨와 지진의 처리 기록을 차례로 누적하기 |
| 필수 | 20261218-B-05-03 | `05_collection_pipeline/run_collection.py` | 수집 기록을 실행별 Manifest로 저장하기 |

### 요청별 결과 구조

날씨·지진·HTML·파일 수집을 시작할 때 각각 UUID v4를 발급합니다. `reuse`와 `snapshot`도 이번 처리에 새 UUID를 발급합니다. `offline`의 API처럼 원천이 없는 경우에도 요청 폴더에 상태와 실패 원인을 담은 `metadata.json`을 저장합니다.

```text
output/
├── <실행 UUID>/
│   ├── collection_manifest.json
│   ├── run_summary.json
│   └── catalog_evidence.csv
└── <요청 UUID>/
    ├── metadata.json
    ├── weather_raw.json
    └── weather_preview.csv
```

요청 폴더의 원본과 미리보기 파일 이름은 소스마다 다릅니다. `raw_path`, `preview_path`, `metadata_path`는 모두 `output/` 기준입니다. `verify_outputs.py <실행 폴더>`로 특정 실행을 고를 수 있습니다.

### 수집기별 설정

각 `collect/<도메인>/`에 설정 파일 `config.json`과 실행 코드 `collector.py`가 있습니다.

| 도메인 | `config.json` 설정 |
|---|---|
| `weather` | API URL, 좌표, 시간대, 조회 기간, 시간별 변수, 원본 파일명, 목표 건수, 라이선스 |
| `usgs` | API URL, 날짜 범위, 최소 규모, 조회 상한과 정렬, 원본 파일명, 목표 건수, 라이선스 |
| `web` | 기본 HTML 소스, 제공 샘플 ID, 승인된 USGS 문서 URL, 링크 추출 상한 |
| `local_file` | 제공 Iris CSV의 샘플 ID, 원본 파일명, 인코딩, 구분자, 목표 행 수, 열 수 |
| `geojson` | 등록 파일에 적용할 확장자와 기본 인코딩 |

API의 `url`과 `params`를 바꾼 뒤 다시 실행하면 3·5교시에서 같은 조건을 사용합니다. 날씨 해석에는 `temperature_2m`과 `precipitation`이 필요하며, 지진 해석에는 `format: geojson`이 필요합니다. `live`는 현재 설정으로 요청합니다. `snapshot`은 현재 설정과 URL 및 파라미터가 일치하는 캡처를 사용합니다. `reuse`는 3교시 기록에 들어 있는 수집 당시의 조건과 원본을 사용합니다.

`--html`을 지정하면 JSON의 기본 HTML 소스보다 우선합니다. `--dataset-id`로 등록된 `.geojson`을 지정하면 최상위 유형을 확인하고 FeatureCollection의 피처 수를 집계합니다. 등록 파일에 인코딩이 지정돼 있으면 그 값을 사용합니다.

### 필수 실행

5교시 검사는 재사용하는 3·4교시 필수 구간도 함께 점검합니다.

```bash
python check.py 5
```

```bash
python 05_collection_pipeline/run_collection.py --mode reuse
python 05_collection_pipeline/verify_outputs.py
```

`reuse`는 앞서 실행한 개별 API 원천을 SHA-256 검증 후 재사용하므로 불필요한 재요청이 없습니다. `--mode live`는 새 요청, `--mode snapshot`은 강사가 실제로 확보한 Snapshot, `--mode offline`은 외부 요청 없이 HTML/Iris를 검사합니다. 승인된 USGS HTML은 `--html usgs`로 선택합니다.
`05_collection_pipeline/output/<실행 UUID>/`의 `collection_manifest.json`, `run_summary.json`, `catalog_evidence.csv`에서 실제 수집 상태와 경로를 확인합니다. 부분 성공은 `partial`로 남깁니다. `verify_outputs.py`는 파일 구조와 무결성을 검사합니다.

`python check.py 5`는 새 요청 경로도 모의로 검사합니다. 실제 reuse에서는 3교시 기록을 사용합니다. 앞 두 소스가 not_run이고 웹과 Iris만 success이면 전체 상태는 partial입니다. 실제 데이터와 실패 원인을 `reports/collection_report.md`와 카탈로그에 기록하세요. 마지막에 `python check.py`로 다섯 교시를 점검하세요.

직접 확보한 원천과 HTML을 선택하려면 `python 05_collection_pipeline/run_collection.py --mode reuse --dataset-id 실제파일ID --html own --html-id 실제HTML_ID`를 사용합니다. ID는 등록한 값으로 바꾸세요.

[전체 순서와 제출 문서](../README.md)

### 12/21에 넘길 파일 구분

이번 파이프라인은 날씨·지진·HTML·Iris 네 출처를 검증합니다. Dry Bean은 2교시에 확인한 원본과 `inspection.json`을 별도로 보관합니다. 수집 결과보고서에서도 두 검증 범위를 구분하고 5교시 Manifest에 Dry Bean을 임의로 추가하지 마세요.
