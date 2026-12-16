# 공통 데이터셋 · Day01 starter
## 바로 사용 가능한 자료
`metadata/dataset_catalog.csv`와 `source_manifest.json`에 각 파일의 출처, 상태, 크기, SHA-256을 기록했습니다. `python tools/verify_datasets.py`로 파일 무결성을 확인하세요. 제공 샘플은 읽기 전용으로 다루고 정제본은 실습별 outputs/에 저장합니다.

| 유형 | 제공 데이터 | 활용 |
|---|---|---|
| 정형 | Iris CSV 150행, 동일 측정값 XLSX, Wine/Diabetes 실제 값 변환 CSV | 행·열, 자료형, 품질 검사 |
| 반정형 | GeoJSON 배포 샘플, OpenCV XML, nginx HTML, USGS 과거 관측값 재표현 JSON | 구조·태그·파싱 |
| 이미지 | Chelsea 실제 고양이 PNG 1장 | 해상도·RGB |
| 신호 | Matplotlib 공개 EEG 800×4 | 원천 float64 값과 파형 |
| 의료영상 | MRI 원천 gzip + 동일 픽셀 기반 교육용 DICOM SC | 태그·픽셀; CT 원본 아님 |
| 문서 | 실제 Biber 배포 PDF | PDF 형식 및 텍스트 추출 |
| 영상 | v9 내장 MP4 시연 샘플 | 형식 확인만; 권리 검토 필요 |

## 미확보 자료 및 다음 수업 준비
- 실제 API Snapshot: `python tools/prepare_snapshots.py --confirm-reviewed` (네트워크 필요). 응답 바이트, 시각, 파라미터, 해시를 저장합니다. 실패하면 미확보 기록을 남깁니다. 이미 내장된 USGS 관측 예시를 API 원본으로 사용하지 않습니다.
- NYC 311 10,000~50,000행: `python tools/acquire_datasets.py nyc --confirm-reviewed --limit 10000` (개인 주소/좌표 미수집).
- MIT-BIH ECG 48개 Record: `python tools/acquire_datasets.py ecg --confirm-reviewed --records 100 101` 먼저 검증; 전체는 `--all-records`. 각 .hea/.dat/.atr 원본 및 다운로드 이력 보존. 48 Record/47 Subjects이므로 이후 subject 단위 split 검토.
- UCI Iris 공식 원천 ZIP: `python tools/acquire_datasets.py iris --confirm-reviewed`.
- Open Images V7: `ACQUISITION_GUIDE.md`의 FiftyOne 절차로 10개 클래스 200~300장 목표. 샘플별 저작자/라이선스·클래스 중첩 및 중복 검수 후 배포.
- 실제 임상 CT DICOM: TCIA LIDC-IDRI의 공개 비식별 Series 3~5개를 NBIA Data Retriever로 선택 다운로드. 임상 원본을 교육용 SC와 분리하고 검토 완료 전 배포 금지.
- PDF·영상·Excel 추가: 공식 출처/이용조건 확인 후 문서 20~30개, 실제 촬영 영상 5~10개, XLSX 5~10개 목표. 현재는 형식 탐색용 starter이며 전체 목표량을 채운 패키지가 아닙니다.

추가 확보한 자료의 메타데이터는 `metadata/acquisition_manifest.jsonl`과 `metadata/downloaded_catalog.csv`에 별도 누적됩니다. 외부 다운로드 및 임상 파일의 개인정보 검수는 실제 강사 PC에서 확인해야 합니다.

## 사용 원칙
이 폴더는 강사가 제공하는 참조/대체 데이터입니다. 모든 실습에서 반드시 사용할 데이터는 아닙니다. 수강생이 확보한 승인 파일은 각 난이도 `data/raw/own/`에 등록하고, `reports/dataset_catalog.csv`에서 출처와 상태를 관리하세요. 각 난이도 README의 `register_data.py` 안내 참조. 제공 원본을 직접 수집한 데이터라고 기록하지 않습니다.
