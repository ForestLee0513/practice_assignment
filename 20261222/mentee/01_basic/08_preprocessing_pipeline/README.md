# 8교시 · 전처리 통합과 결과 인계

## practice_data 실행

기본 실행은 이 날짜 폴더의 `practice_data`를 사용합니다.

```bash
python 08_preprocessing_pipeline/main.py
python 08_preprocessing_pipeline/verify_outputs.py
```

1. **raw** — `practice_data/documents`와 `practice_data/vision`을 읽습니다.
2. **inspect / route** — 문서·OCR 비교 자료·사진의 형식을 분류합니다. 사진 경로, 클래스, SHA-256을 `vision/sources.csv`와 대조합니다.
3. **parse / decode** — 텍스트 PDF의 내장 텍스트를 읽고 스캔 PDF의 네 페이지는 4교시의 OpenCV 회색조·Otsu 전처리와 pytesseract 영문 OCR로 처리합니다. HTML 표와 Excel 검수표를 구조화하고, OpenCV로 동물 사진의 RGB 픽셀을 읽어 224×224 PNG로 저장합니다. OCR 비교 이미지 네 장은 같은 두 전처리 방식으로 인식하고, 참조 문자열 대비 CER·WER을 별도 기록합니다.
4. **validate / export** — 원천 해시, PDF 페이지 및 텍스트, Chunk 원문 위치, 이미지와 후보 라벨을 검증합니다. 성공 결과만 `outputs/latest.json`에 등록합니다.

다른 입력 위치는 두 명령에 동일한 `--raw 경로`를 전달합니다. Tesseract의 영문 언어 데이터 위치를 지정하려면 실행 시 `--tessdata 경로`를 사용합니다.

결과는 보충 실습 단위로 보관합니다. 문서와 Chunk는 12/23 인계 건수에서 제외하며, 이미지 출처와 이용 조건은 함께 저장된 `vision_sources.csv`에 기록됩니다. 사진 라벨은 출처표에서 얻은 검수 후보입니다.

## 공통 교재 데이터 실행

- 강의자료 69~77p, 실습 안내 77p
- 기본 · TODO 2개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

기존 연습 결과를 재사용하지 않고 1~7교시 함수를 새 폴더에서 차례로 호출합니다. 품질 조건을 만족한 실행만 내보내고 산출물 검증까지 진행합니다.

## 1. 시작 전 확인

1~7교시의 코드, 이번 교시의 pipeline.py, 검수표가 필요합니다. 8교시 명령은 main.py에서 시작합니다.

## 2. 구현 위치와 완료 기준

[pipeline.py](pipeline.py)에서 다음 번호를 찾으세요. 각 TODO 지시를 읽고 예외를 발생시키는 줄만 구현으로 바꾸세요. 주석과 그 밖의 제공 코드는 유지하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-B-08-01 | 앞 교시 함수를 같은 조건으로 다시 실행하기 | 새 통합 폴더의 stages에 7개 폴더가 있고 각 stage_manifest.json의 status가 completed인지 보세요. |
| 20261222-B-08-02 | 품질 조건을 만족할 때만 내보내기 | 허용되지 않은 상태와 오류가 있는 경우 모두 최종 복사가 시작되지 않아야 합니다. 정상 결과에서도 training_approved는 거짓입니다. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `preprocessing_report.docx`에 실행 폴더, 건수와 이번 실행의 `figures/pipeline_counts.png`를 삽입합니다. `dataset_specification.docx`에는 경로·필드·제한·재현 절차를 남기고 12월 23일 ETL에서 검토할 사항을 구분합니다.

## 4. 실행과 출력 해석

터미널에서 `01_basic` 폴더를 열고 실행하세요. 구현 파일은 pipeline.py이며 실행 진입점은 main.py입니다.

```bash
python 08_preprocessing_pipeline/main.py --course-defaults
python 08_preprocessing_pipeline/verify_outputs.py
```

화면의 OUTPUT 경로 또는 `08_preprocessing_pipeline/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`preprocessing_manifest.json`에서 단계 7개와 출력 해시를 확인합니다. `quality_report.json`, `documents.jsonl`, `chunks.jsonl`, `extracted_tables.csv`, `excel_records.jsonl`, `images/`, `labels.csv`를 확인하세요. 검증 성공 표시는 verified_review_required입니다.

## 5. 자주 틀리는 지점

해시가 다르면 기록 파일을 고치지 말고 코드·원천·검수표·최신 실행 이름을 대조하세요. 실패한 실행은 인계하지 않습니다. 코드 수정 후 main.py부터 다시 실행합니다.

공통 데이터로 `python tests/test_pipeline.py`를 실행하고 44개 검사 결과를 확인합니다. 문서 작성이 끝나면 `python check_submission.py`로 제출 형식을 점검합니다. 테스트가 임시 폴더에 만든 결과는 인계하지 않습니다.
