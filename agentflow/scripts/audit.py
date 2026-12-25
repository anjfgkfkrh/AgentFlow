"""무작위 감사 뽑기와 감사 결과 기록.

감사는 강제가 아니라 추천이다. 이 스크립트는 뽑기와 적기만 하고, 리뷰를 붙일지는 사람이 승인한다.
기록은 $AGENTFLOW_HOME/audit.jsonl(기본 ~/.agentflow/audit.jsonl)에 한 줄씩 쌓인다.
기록에는 review를 길에서 뺀 근거(why)를 적는다.

쓰는 법:
  python3 audit.py roll <rate>
      rate(0~1)의 확률로 `audit`, 아니면 `skip`을 찍는다.
  python3 audit.py add <프로젝트> --flow F --why W --result R --record P
      감사 결과 한 줄을 적고 `기록: audit.jsonl`을 찍는다. R은 pass·send-back·reject.
  오류면 stderr에 `감사 오류: …`를 쓰고 1로 끝난다.
"""
import argparse
import json
import random
import sys
from datetime import date
from pathlib import Path
from typing import Optional

from user_home import Hidden, user_home

RESULTS = ("pass", "send-back", "reject")
FILE = "audit.jsonl"
USAGE = "쓰는 법: audit.py roll <rate> | add <프로젝트> --flow F --why W --result R --record P"


class AuditError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise AuditError(USAGE)


def _path() -> Path:
    return user_home() / FILE


def roll(rate: float, rand=random.random) -> bool:
    return rand() < rate


def add(project: Path, flow: str, why: str, result: str, record: str, today: Optional[str] = None) -> dict:
    if result not in RESULTS:
        raise AuditError(f"result는 {', '.join(RESULTS)} 중 하나여야 한다: {result}")
    if not str(why).strip():
        raise AuditError("why는 비울 수 없다: review를 뺀 근거를 적는다")
    row = {"date": today or date.today().isoformat(), "project": str(Path(project).resolve()),
           "flow": flow, "why": why, "result": result, "record": record}
    path = _path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError as e:  # 샌드박스가 이 폴더를 읽기 전용으로 보여 줄 수 있다
        raise AuditError(f"{path} cannot be written here ({e.strerror}); run it outside the sandbox") from e
    return row


def read() -> list:
    path = _path()
    if not path.is_file():
        return []
    rows = []
    for line in path.read_bytes().split(b"\n"):
        try:
            row = json.loads(line.decode("utf-8"))
        except ValueError:  # UnicodeDecodeError와 JSONDecodeError 모두 ValueError
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def _same(project, here: str) -> bool:
    if not isinstance(project, str) or not project:
        return False
    try:
        return str(Path(project).resolve()) == here
    except (OSError, ValueError, RuntimeError):
        return False


def stats(rows: list, project: Path) -> tuple:
    here = str(Path(project).resolve())
    rows = [r for r in rows if isinstance(r, dict)]
    mine = [r for r in rows if _same(r.get("project"), here)]
    missed = lambda rs: sum(1 for r in rs if r.get("result") != "pass")
    return missed(mine), len(mine), missed(rows), len(rows)


def main(argv: list) -> int:
    try:
        if len(argv) == 2 and argv[0] == "roll":
            try:
                rate = float(argv[1])
            except ValueError:
                raise AuditError(f"rate는 0~1 숫자여야 한다: {argv[1]}")
            if not 0 <= rate <= 1:
                raise AuditError(f"rate는 0~1 숫자여야 한다: {argv[1]}")
            print("audit" if roll(rate) else "skip")
            return 0
        if len(argv) >= 2 and argv[0] == "add":
            p = _Parser(prog="audit.py add")
            p.add_argument("project")
            for k in ("flow", "why", "result", "record"):
                p.add_argument(f"--{k}", required=True)
            a = p.parse_args(argv[1:])
            add(Path(a.project), a.flow, a.why, a.result, a.record)
            print(f"기록: {FILE}")
            return 0
        raise AuditError(USAGE)
    except (AuditError, Hidden) as e:
        print(f"감사 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
