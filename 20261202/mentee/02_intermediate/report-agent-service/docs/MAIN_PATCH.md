# main.py 최소 변경 계약 (강의 26~27p)
기존 `app/main.py`의 import에 다음을 추가한다. `JSONResponse`는 유지한다.
```python
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
```
기존 `create_app()` 안에서 두 Router 등록 뒤, `return app` 바로 앞에 다음만 추가한다.
```python
    static_dir = Path(__file__).resolve().parent / 'static'
    app.mount('/static', StaticFiles(directory=static_dir), name='static')

    @app.get('/', include_in_schema=False)
    def index():
        return FileResponse(static_dir / 'index.html')
```
`app/static/`은 세 파일을 생성한 후 서버를 재시작한다. 기존 title/version 유지 가능; 참조 구현은 Day33 Report Agent Service / 1.2로 표기만 변경한다. 기존 Runtime, Lifespan, Router, 예외 처리 등은 변경하지 않는다. 자동 변경 검사는 위 AST 형태를 기준으로 한다(공백·인용부호 차이 허용). 다른 동등한 구현은 강사가 직접 Diff를 검토해야 하며, 실습에서는 위 최소 Patch를 사용한다. 정적 파일 경로 이외의 소스·.env는 제공하지 않는다.
