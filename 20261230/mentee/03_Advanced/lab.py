"""과제 진행 상황만 판별합니다. 실행 결과의 정확성은 교시별 확인 절차로 판단합니다."""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# 현재 폴더의 .env만 읽고, Git Bash에 직접 지정한 값은 우선합니다.
try:
    from dotenv import load_dotenv
except ImportError:
    raise SystemExit("python -m pip install -r requirements.txt 실행 후 같은 Python에서 다시 시작하세요.")
# 터미널에서 지정한 값과 두 날짜의 독립 설정을 우선합니다. 기존 .env는 수정하지 않습니다.
for settings_file in ("day06.local.env", "day07.local.env", ".env"):
    load_dotenv(ROOT / settings_file, override=False, interpolate=False, encoding="utf-8-sig")

PLAN = json.loads((ROOT / "tasks.json").read_text("utf8"))

class Need(NotImplementedError):
    def __init__(self, tag):
        task = next(x for x in PLAN if x["id"] == tag)
        super().__init__(f"{task['file']}의 {tag} · {task['title']} 문제를 먼저 완성하세요. "
                         "해당 부분의 raise 문을 지우고 같은 들여쓰기로 작성하세요.")

def remaining(hour=8):
    ids = set()
    for filename in sorted({t["file"] for t in PLAN if t["hour"] <= hour}):
        src = (ROOT / filename).read_text("utf-8-sig")
        try:
            tree = ast.parse(src, filename)
        except SyntaxError as exc:
            raise SystemExit(f"{filename} {exc.lineno}행의 문법을 확인하세요. {exc.msg}")
        for n in ast.walk(tree):
            if (isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
                    and n.func.id=="Need" and n.args and isinstance(n.args[0],ast.Constant)):
                ids.add(n.args[0].value)
    return [t for t in PLAN if t["id"] in ids]

def require(hour):
    todo = [t for t in remaining(hour) if t["hour"] <= hour]
    if todo:
        first = todo[0]
        raise SystemExit(f"[{first['hour']}교시] {Need(first['id'])}")

def save_result(name, data):
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    (out / (name + ".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),"utf8")

if __name__ == "__main__":
    import sys,importlib.metadata as pkg
    print("Python",sys.version.split()[0], "·",ROOT.name)
    for p in ["torch","torchvision","pillow","fastapi","uvicorn","httpx","pydantic","langchain-core","python-dotenv"]:
        try:print(p,pkg.version(p))
        except pkg.PackageNotFoundError:print(p,"설치 필요")
    try:
        import torch,torchvision
        print("사용 장치",torch.cuda.get_device_name() if torch.cuda.is_available() else "CPU · 학습 명령에 --device cpu 추가")
    except Exception as exc:
        print("torch와 torchvision의 호환성을 확인하세요.",exc)
    print("\n번호는 작성 위치입니다. 빈칸이 없어도 실행으로 검증하세요.")
    pending=remaining()
    for h in range(1,9):
        print(f"{h}교시",", ".join(t["id"]+" "+t["file"] for t in pending if t["hour"]==h) or "빈칸 없음")
