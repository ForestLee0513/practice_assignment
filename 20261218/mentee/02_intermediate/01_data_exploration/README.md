# Intermediate · 수강생용

교시 폴더에서 터미널을 열었다면 `cd ..`로 `02_intermediate`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

과제 번호를 검색하고 BEGIN과 END 사이의 `raise NotImplementedError(...)` 한 줄을 지우세요. 같은 들여쓰기로 필요한 코드를 작성합니다. 두 경계 주석은 남기고 저장하세요.

## 1교시 · 원천 탐색과 수집 계획

강의 6~18쪽 · 실습 20분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | I01 | `01_data_exploration/01_data_source.py` | Iris 측정값을 표로 읽기 |
| 필수 | I02 | `01_data_exploration/01_data_source.py` | GeoJSON에서 지리 객체 목록 반환하기 |
| 필수 | I03 | `01_data_exploration/01_data_source.py` | 이미지 크기와 중앙 픽셀 기록하기 |
| 선택 | I04 | `01_data_exploration/inspect_extra.py` | Excel 시트 목록과 XML 루트 확인하기 |
| 선택 | I05 | `01_data_exploration/inspect_extra.py` | 원천별 크기와 해시를 카탈로그에 기록하기 |

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```powershell
python check.py 1
```

계획서와 출처 검토서를 연 뒤 수집 목적과 원천별 이용 조건을 기록합니다. 실제 파일 세 개를 열어 구조를 확인합니다.

```powershell
python 01_data_exploration/01_data_source.py
```

`01_data_exploration/outputs/inspect_*/inspection.json`에서 Iris 150행·5열, 지리 객체 58건, 사진 451×300과 3채널을 확인합니다. GeoJSON은 선거구 예시입니다. 2교시 지진 관측 파일과 구별하세요. `reports/data_collection_plan.md`의 계획과 `common/config.py`의 설정이 일치해야 합니다. 공식 URL이 있는 추가 데이터 후보 1개를 조사하고 `reports/source_review.md`와 `reports/dataset_catalog.csv`에 기록하세요.

### 선택 실습과 제공 예제

```powershell
python check.py 1 --extra
```

기본 실행과 별도입니다. Excel·XML·신호를 확인하려는 경우에만 실행합니다.

```powershell
python 01_data_exploration/inspect_extra.py
```

`01_data_exploration/outputs/catalog_*/`의 extra_inspection.json과 catalog_evidence.csv를 비교합니다.

[전체 순서와 제출 문서](../README.md)
