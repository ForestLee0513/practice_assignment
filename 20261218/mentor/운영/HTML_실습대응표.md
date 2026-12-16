# v13 강의자료와 실습자료 v4 대응표 (47페이지)
| 페이지 | 실습 | 구현 파일 | 산출물 |
|---|---|---|---|
| 6~9 | 직무·문서·계획 | reports/data_collection_plan.md, source_review.md | 계획·품질 기준·출처 검토 |
| 10~18 | 실습01 | 01_data_source.py, inspect_extra.py(응용+), view_data.py(선택) | inspection.json (Dry Bean 포함), catalog |
| 19~28 | 실습02 | 02_weather.py, 02_api_collection.py, 02_geocoding.py, 02_pagination.py(응용+), 02_sec.py, optional/02_naver_local.py | 원천 API JSON, 파생 CSV, collection_record |
| 29~38 | 실습03 | 03_web_scraping.py, register_html.py, fetch_allowed_html.py, download_file.py | HTML, extracted.json, 출처 및 파일 이력 |
| 39~47 | 실습04 | collector.py, run_collection.py, verify_outputs.py, common/utils/(심화) | collection_manifest.json, run_summary.json, catalog_evidence.csv, collection_report.md |

구현상 조정: 강의의 단일 raw 파일명은 유지하고 실행별 폴더를 추가해 덮어쓰기를 방지합니다. 통합 기본 모드는 reuse(개별 API 실습 결과 재사용)이고 새 HTTP 요청은 live로 명시합니다. USGS HTML 원본 미확보 시 강의 내장 nginx 실제 배포 HTML로 Parsing을 실습하며 USGS 응답으로 표시하지 않습니다. 실습 04는 실제 제공 Iris도 포함합니다.

## 교시별 재구성
각 파일은 실습 01 `01_data_exploration/`, 실습 02 `02_api_collection/`, 실습 03 `03_web_collection/`, 실습 04 `04_collection_pipeline/`에 배치. API 설정과 원천 저장 지원은 `common/`으로 이동. Advanced의 API/Web Collector 본체도 각각 2·3교시 스크립트에 배치하고, 4교시에서 import하여 통합합니다. `utils/`는 common에 배치. 강의의 원래 파일명은 유지하며, 실행 경로만 변경. 직접 확보 데이터 등록은 1교시 register_data.py, 탐색 및 통합 선택은 `--own`, `--dataset-id`, `--html-id`.

## 12/18 배포 시 설명할 차이

| 강의 쪽 | 배포본 기준 진행 방법 |
|---|---|
| 4~5 | 12/24 인프라·Agent 배포, 12/28 정형 DNN, 12/29 CNN, 12/30 시퀀스와 Agent 연결 |
| 7·9·46 | 강사용 문서작성예시의 첫 네 문서는 Dry Bean의 실측값으로 작성했다. 수집 시점과 실행 근거는 본인 결과를 사용한다. |
| 11·16~18 | 15개 원천 중 Dry Bean은 13,611행 · 16개 특성 · 7품종이다. 1교시 탐색은 원본을 그대로 보존한다. |
| 12~13 | 도시 58곳 중 첫 지점인 서울의 경도와 위도를 읽는다. OpenCV XML에서 모델 너비·높이를 찾고 이용 고지와 Apache 2.0 전문을 함께 확인한다. |
| 14~15 | 합성 파형의 시간축을 계산한 뒤 테스트 패턴과 DICOM의 중앙 픽셀을 비교한다. 실제 환자 정보나 측정값으로 해석하지 않는다. |
| 16~17 | 직접 제작한 MP4의 프레임 번호와 위치 CSV를 맞춘다. Wine의 열 배치와 품종 번호 변경 기록을 확인한다. 로컬 추가 예제와 결과물은 제출에서 제외한다. |
| 22·26 | Git Bash에서 선택한 난이도의 .env만 준비한다. 필수 실습에는 네 값이 필요 없다. check_env.py로 입력 상태만 확인한다. |
| 27~28 | 2교시의 요청 기록과 성공 시 저장되는 raw 파일을 구분한다. 2교시 첫 과제는 Basic 기준 20261218-B-02-01이다. |
| 33·36·38·40 | student 표기는 mentee로 읽는다. nginx 제공 HTML이 기본이며 실행 결과는 각 교시 outputs 아래에 있다. |
| 41~47 | 4교시 기본값은 reuse다. offline은 외부 API 미호출로 기록한다. Dry Bean은 1교시 검사와 인수인계 대상으로 분리한다. |
