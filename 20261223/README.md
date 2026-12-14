# Day04 · 12월 23일 AI Data ETL Pipeline

## 0. 사전 준비 (강사 권장)
Day04는 Windows 11에 직접 설치한 PostgreSQL/pgvector 및 기존 venv를 사용합니다. Docker/WSL은 필수 아님. 강의자료 v2 기준 8교시, 기본 문서 6종, 선택 3종. 실제 DB/E5 검수 전에는 전체 실행 성공을 보장하지 않습니다.

### Python 및 패키지
VS Code의 Terminal에서 기존 venv를 선택·활성화하고 `python -V`, `python -m pip show torch`로 실제 인터프리터 확인. Python 3.10 이상을 권장합니다. 기존 torch/CUDA는 삭제하거나 강제로 업그레이드하지 않습니다.
```powershell
python -m pip install -r requirements.txt
python -m pip install -r requirements_db.txt
# 이미 sentence-transformers와 호환 모델 라이브러리가 설치돼 있다면 재설치하지 않아도 됩니다.
python -m pip install -r requirements_model.txt
python -m pip check
python check_environment.py
```
`requirements.txt`는 파일 검사용, DB/모델 두 파일은 실제 전체 실습에 필요합니다. 모델 패키지를 설치하기 전 기존 torch를 확인하세요. 실제 수업 PC에서 호환 버전을 확인 후 동일 버전을 사용합니다. DB 드라이버와 모델은 이 제작 환경에서 설치/실행하지 못했습니다.

### PostgreSQL 및 pgvector (강사/관리자 작업)
1. pgAdmin에서 **관리용 postgres DB**에 연결합니다. 기존 Agent/RAG 서비스 DB와 분리합니다. `01_basic/sql/01_create_db.sql`의 `CREATE DATABASE day04_etl;`을 DB 생성 권한으로 Auto-commit 상태에서 한 번 실행합니다. 기존 day04_etl이 있다면 삭제하지 말고 교육용인지 확인합니다. 권한이 없다면 관리자가 실습 계정 소유의 DB를 생성합니다.
2. pgAdmin의 day04_etl Query Tool을 새로 엽니다. `SELECT current_database();` 결과가 `day04_etl`인지 확인. `SELECT name,default_version,installed_version FROM pg_available_extensions WHERE name='vector';` 결과가 없으면 서버용 pgvector 설치가 필요합니다. Python의 pgvector 패키지 설치와 다릅니다. 현재 PostgreSQL 서버 버전과 Windows 배포 파일을 맞춰야 합니다. 이번 코드는 pgvector 0.7 이상(public Schema)을 요구합니다.
3. 관리자가 `01_basic/sql/02_enable_vector.sql`을 실행합니다. 기존 서버에 이미 extension이 활성화돼 있다면 해당 버전·Schema를 확인합니다. `01_basic/sql/schema.sql`을 실제 교육용 DB에서 실행할 수 있습니다. DDL은 CREATE IF NOT EXISTS로 작성되며 기존 서비스 테이블 삭제는 하지 않습니다. 각 수강생의 로컬 실습 계정에는 해당 교육용 DB/Schema에서 필요한 생성·조회·삽입·임시 테이블 권한만 부여합니다.
4. 같은 PowerShell Terminal에서 실제 접속 정보 입력:
```powershell
$env:PGHOST = "127.0.0.1"
$env:PGPORT = "5432"
$env:PGDATABASE = "day04_etl"
$env:PGUSER = "실제실습계정"
```
비밀번호는 `%APPDATA%\postgresql\pgpass.conf`에 `127.0.0.1:5432:day04_etl:계정:비밀번호` 형식으로 저장하고 접근권한을 보호합니다. 다른 host/port면 같은 값으로 맞춥니다. 비밀번호를 코드/Git/보고서에 기록하지 않습니다. `.env.example`는 참고용이며 자동 로드되지 않습니다.
```powershell
python check_environment.py --db
```
2교시 `dbcheck`는 실제 DDL을 확인/생성합니다. 동일 로컬 DB에서 여러 난이도를 실행하면 기존 Key 때문에 신규 적재가 0일 수 있습니다. 현재 입력 Key의 실제 조회 결과가 검증 기준입니다. 전체 COUNT는 새 DB에서만 기준 수와 일치합니다.

### E5 사전 캐시
기존 1학기 모델 `intfloat/multilingual-e5-small`을 재사용합니다. 인터넷 다운로드가 필요하면 강사 승인 하에 사전 준비 시간에 한 번 실행합니다. CPU용이며 원격 코드 실행을 허용하지 않습니다.
```powershell
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('intfloat/multilingual-e5-small', device='cpu', trust_remote_code=False)"
python check_environment.py --model
```
같은 Windows 계정/venv의 Hugging Face 캐시를 사용합니다. 사전 확인 결과의 실제 snapshot revision을 `$env:E5_REVISION = "실제40자리revision"`으로 지정하면 모델 버전이 고정됩니다. 실행 중에는 local_files_only=True로 다운로드하지 않습니다. 모델 캐시 경로가 다르면 HF_HOME/HF_HUB_CACHE를 실제 기존 경로에 맞추세요. `--model`은 캐시와 모델 차원을 확인하며 실제 문서 추론은 4교시 preview에서 수행합니다. 모델 가중치는 ZIP에 포함하지 않습니다.

## 1. 실습 진행
하위 01_basic / 02_intermediate / 03_advanced 중 하나를 VS Code 폴더로 열고 각 교시 README대로 진행합니다. TODO를 완료한 뒤 해당 NotImplementedError 줄을 제거합니다. 강사용은 정답 코드로 실행합니다. 5·6교시는 별도 필수 문서 없음. 권리 확인 후에만 `--confirm-use-rights` 사용.

## 2. 문제 해결
| 증상 | 확인 방법 |
|---|---|
| psycopg 없음 | 같은 python에서 requirements_db.txt 설치 확인 |
| OperationalError | Windows PostgreSQL 서비스, port, 계정, pgpass, pg_hba/권한 확인 |
| vector 확장 없음 | 서버 pg_available_extensions와 대상 DB 활성화 확인 |
| Schema/PK/FK 오류 | day04_etl에서 schema.sql 및 기존 테이블 호환 여부 확인; 삭제로 해결하지 않음 |
| E5 캐시 없음 | 승인된 사전 다운로드, 사용자 계정, 캐시 경로, revision 확인 |
| Token 한도 초과 | Day03 Chunk 규칙 재검토, 원천 재전처리; 강제 잘라내지 않음 |
| 해시 불일치 | 원본 실행 폴더와 manifest 전체를 복사했는지 확인 |
| NotImplementedError | 해당 교시 TODO ID 및 힌트 확인 |
| Windows 한글 경로 | 짧은 루트 경로 권장(C:\workspace\Day04), JSON 경로는 / 사용 |

오프라인 검사 명령은 `--offline` 옵션을 사용합니다. 해당 단계는 DB/E5 not_run입니다. DB 접속과 실제 모델은 수업 환경에서 성공해야 합니다. 실행 증빙·실행 ID와 실제 값으로 문서를 작성하세요.

## 3. 라이선스 및 데이터
공통 5개 원천과 실제 선행 결과를 보존했습니다. 데이터 카탈로그 및 licenses 참고. 원천의 교육용 재배포·저장·Embedding 권리를 강사가 확인해야 합니다. Day01 weather/usgs는 not_run이므로 실시간 API 성공 데이터로 취급하지 않습니다. 미검토 MRI/EEG/영상 등 이번 실습에 불필요한 원천은 제외했습니다. 기존 서비스/운영 DB에는 사용하지 않습니다. 

## 공식 참고 자료
- PostgreSQL INSERT: https://www.postgresql.org/docs/current/sql-insert.html
- psycopg 3: https://www.psycopg.org/psycopg3/docs/
- pgvector: https://github.com/pgvector/pgvector
- E5 모델 카드: https://huggingface.co/intfloat/multilingual-e5-small

## 배포 전 확인
파일 기반 검수는 완료했으나 Windows PostgreSQL·pgvector·E5 실환경 실행 검증은 미완료입니다. 강사는 README에 따라 실제 환경을 준비하고 `live_smoke.py` 검증을 통과시킨 후 수강생에게 배포합니다.

## 재검수판(v2)
실행 ID/DB 상태, 전체 매핑 fingerprint, 전달 파일 목록 검사를 보강했습니다. 기존 v1 실행 결과를 v2의 완료 결과로 재사용하지 말고 새 실행을 생성하세요. 강의자료 본문 및 문서 양식은 변경하지 않았습니다. 실제 PostgreSQL·pgvector·E5 실행은 강사 PC 검증이 필요합니다.

실환경 검수 명령을 실행하면 `live_validation/live_<ID>/live_validation_summary.json`에 실제 단계별 결과와 통합 검증 건수가 기록됩니다. 이 파일은 강사 PC 실행 후 생성되며 배포본에 성공 기록을 미리 넣지 않습니다. `status=passed`와 선택한 모든 난이도 완료를 확인하세요.
