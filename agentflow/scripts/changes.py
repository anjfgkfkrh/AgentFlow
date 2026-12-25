"""흐름을 쓰며 바꿨지만 블록이나 설정으로 저장하지 않은 변경의 장부.

같은 변경이 또 나왔는지, 저장을 권할지는 메인이 판단한다. 이 스크립트는 적기, 보이기, 지우기만 한다.
기록은 $AGENTFLOW_HOME/changes.jsonl(기본 ~/.agentflow/changes.jsonl)에 한 줄씩 쌓인다.

쓰는 법:
  python3 changes.py add <프로젝트> --flow F --change C --why W
      바꾼 것과 근거 한 줄을 적고 `기록: changes.jsonl`을 찍는다. 글 속의 탭과 줄바꿈은 빈칸이 된다.
  python3 changes.py list <프로젝트> [--flow F]
      이 프로젝트의 줄만 `<id>\t<날짜>\t<흐름>\t<바꾼 것>\t<근거>`로 찍는다. id는 그 줄(줄 끝 빼고)의
      sha256 앞 8자리라, 다른 세션이 줄을 지우거나 더해도 바뀌지 않는다.
  python3 changes.py remove <프로젝트> <id>…
      그 줄들을 지우고 지운 줄을 list와 같은 모양으로 찍는다. 똑같은 줄은 id도 같아 함께 지워진다.
      지금 이 프로젝트의 줄에 없는 id가 하나라도 있으면 아무것도 지우지 않는다.
  오류면 stderr에 `변경 기록 오류: …`를 쓰고 1로 끝난다.
"""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import sys
from datetime import date
from pathlib import Path
from typing import Optional

from audit import _same
from user_home import Hidden, user_home

FILE = "changes.jsonl"
LOCK = "changes.lock"
USAGE = ("쓰는 법: changes.py add <프로젝트> --flow F --change C --why W | list <프로젝트> [--flow F]"
         " | remove <프로젝트> <id>…")


class ChangesError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ChangesError(USAGE)


def _path() -> Path:
    return user_home() / FILE


@contextlib.contextmanager
def _locked():
    home = _path().parent
    home.mkdir(parents=True, exist_ok=True)
    with (home / LOCK).open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def _flat(text) -> str:
    return " ".join(str(text).split())


def _lines() -> list:
    """파일의 줄들을 줄 끝까지 바이트 그대로."""
    path = _path()
    if not path.is_file():
        return []
    with path.open("rb") as f:
        return f.readlines()


def _id(line: bytes) -> str:
    return hashlib.sha256(line.rstrip(b"\r\n")).hexdigest()[:8]


def _mine(lines: list, project: Path) -> dict:
    """이 프로젝트의 줄만 {줄 자리: (id, 기록)}. 깨진 줄은 건너뛴다."""
    here = str(Path(project).resolve())
    rows = {}
    for at, line in enumerate(lines):
        try:
            row = json.loads(line.decode("utf-8"))
        except ValueError:  # UnicodeDecodeError와 JSONDecodeError 모두 ValueError
            continue
        if isinstance(row, dict) and _same(row.get("project"), here):
            rows[at] = (_id(line), row)
    return rows


def add(project: Path, flow: str, change: str, why: str, today: Optional[str] = None) -> dict:
    row = {"date": today or date.today().isoformat(), "project": str(Path(project).resolve()),
           "flow": _flat(flow), "change": _flat(change), "why": _flat(why)}
    for key in ("change", "why"):
        if not row[key]:
            raise ChangesError(f"{key}는 비울 수 없다")
    data = (json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8")
    with _locked():
        lines = _lines()
        if lines and not lines[-1].endswith(b"\n"):  # 끊긴 줄에 붙으면 새 기록까지 깨진다
            data = b"\n" + data
        with _path().open("ab") as f:
            f.write(data)
    return row


def read(project: Path, flow: Optional[str] = None) -> list:
    """이 프로젝트의 (id, 기록)들."""
    return [(i, r) for i, r in _mine(_lines(), project).values() if flow is None or r.get("flow") == _flat(flow)]


def remove(project: Path, ids: list) -> list:
    with _locked():
        lines = _lines()
        mine = _mine(lines, project)
        gone = {at: found for at, found in mine.items() if found[0] in ids}
        bad = sorted(set(ids) - {i for i, _ in gone.values()})
        if bad:
            raise ChangesError(f"이 프로젝트의 줄에 없는 id다: {', '.join(bad)}. 아무것도 지우지 않았다")
        path = _path()
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(b"".join(line for at, line in enumerate(lines) if at not in gone))
        os.replace(tmp, path)
    return list(gone.values())


def _show(rows: list) -> None:
    for i, row in rows:
        print("\t".join([i, *(_flat(row.get(k, "")) for k in ("date", "flow", "change", "why"))]))


def main(argv: list) -> int:
    try:
        cmd = argv[0] if argv else ""
        if cmd not in ("add", "list", "remove"):
            raise ChangesError(USAGE)
        p = _Parser(prog=f"changes.py {cmd}")
        p.add_argument("project")
        if cmd == "add":
            for k in ("flow", "change", "why"):
                p.add_argument(f"--{k}", required=True)
        elif cmd == "list":
            p.add_argument("--flow")
        else:
            p.add_argument("ids", nargs="+")
        a = p.parse_args(argv[1:])
        if cmd == "add":
            add(Path(a.project), a.flow, a.change, a.why)
            print(f"기록: {FILE}")
        elif cmd == "list":
            _show(read(Path(a.project), a.flow))
        else:
            _show(remove(Path(a.project), a.ids))
        return 0
    except (ChangesError, Hidden, OSError, UnicodeError) as e:
        print(f"변경 기록 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
