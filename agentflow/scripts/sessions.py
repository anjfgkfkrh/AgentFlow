"""agentflow·테스트가 띄운 claude·codex·agy 세션을 장부에 적고, 나열하고, 지운다.

판단은 하지 않는다. 무엇을 지울지는 사람이 제목을 보고 정한다(close·fix --issues·부탁).

쓰는 법:
  python3 sessions.py mark <claude|codex|agy> [--home <codex 홈>]
      띄우기 전에 지금 세션 목록을 찍어 두고 찍은 파일 경로를 찍는다.
      claude는 `<경로>\t<uuid>`를 찍는다. 그 uuid로 `claude --session-id <uuid>`를 띄운다.
  python3 sessions.py record <찍은 파일> --project <프로젝트> [--stage <단계>] --name <이름>
      띄운 뒤(첫 턴이 끝난 뒤) 새로 생긴 세션을 장부에 적고 `기록: <n>개`를 찍는다.
      claude는 mark의 uuid만 적는다. 그 세션 파일이 없으면 stderr에 `없음: <uuid>`를 쓴다.
  python3 sessions.py list [--project P] [--stage S] [--tag agentflow|test]
      맞는 장부 줄을 `<번호>\t<하네스>\t<날짜 시각>\t<제목>`으로 찍는다. 이미 사라진 세션은
      장부에서 빼고 stderr에 `없음: <id>`를 쓴다.
  python3 sessions.py clean [거르기] [--keep 1,3 | --forget]
      list와 같은 번호로, --keep 번호를 빼고 지운다. 지운 줄과 남긴 줄은 장부에서 뺀다.
      --forget은 지우지 않고 장부에서만 뺀다. 지우기 실패는 장부에 남기고 stderr에
      `실패: <id> <이유>`를 쓰고 1로 끝난다.
  장부: $AGENTFLOW_HOME/sessions.jsonl(기본 ~/.agentflow). 태그는 AGENTFLOW_SESSION_TAG=test면
  test, 아니면 agentflow.
"""
import argparse
import contextlib
import datetime
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

HARNESSES = ("claude", "codex", "agy")
TITLE_LEN = 80
CODEX_FILE = re.compile(r"^rollout-\d{4}-\d\d-\d\dT\d\d-\d\d-\d\d-(.+)\.jsonl$")
AGY_ROW = re.compile(r"^([0-9a-f-]{36})\s+\S+ \S+\s+\S+ \S+\s+\S+\s+(.*)$")


class DeleteError(Exception):
    pass


def af_home():
    return Path(os.environ.get("AGENTFLOW_HOME") or Path.home() / ".agentflow")


def claude_dir():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def agy_dir():
    return Path(os.environ.get("AGENTFLOW_AGY_DIR") or Path.home() / ".gemini/antigravity-cli")


def codex_home(home):
    return Path(home or os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()


def ledger_path():
    return af_home() / "sessions.jsonl"


@contextlib.contextmanager
def locked():
    af_home().mkdir(parents=True, exist_ok=True)
    with open(af_home() / "sessions.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def read_ledger():
    p = ledger_path()
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_ledger(entries):
    p = ledger_path()
    tmp = p.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries), encoding="utf-8")
    tmp.replace(p)


# ---- 세션 위치 ----

def codex_files(home):
    files = {}
    for f in (home / "sessions").rglob("rollout-*.jsonl"):
        m = CODEX_FILE.match(f.name)
        if m:
            files[m[1]] = f
    return files


def claude_file(sid):
    return next((claude_dir() / "projects").glob(f"*/{sid}.jsonl"), None)


def existing_ids(harness, home):
    if harness == "codex":
        return set(codex_files(home))
    if harness == "agy":
        return {f.stem for f in (agy_dir() / "conversations").glob("*.db")}
    return set()


def exists(entry):
    sid = entry["id"]
    if entry["harness"] == "claude":
        return claude_file(sid) is not None
    if entry["harness"] == "codex":
        return sid in codex_files(Path(entry["home"]))
    return (agy_dir() / "conversations" / f"{sid}.db").exists()


# ---- 제목 ----

def first_line(text):
    for line in str(text).splitlines():
        if line.strip():
            return line.strip()[:TITLE_LEN]
    return ""


def agy_titles():
    try:
        out = subprocess.run(["agy", "conversations", "list"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        return {}
    return {m[1]: m[2].strip() for m in map(AGY_ROW.match, out.splitlines()) if m}


def claude_title(sid):
    f = claude_file(sid)
    for line in f.read_text(encoding="utf-8").splitlines() if f else []:
        d = json.loads(line)
        if d.get("type") == "user":
            content = d.get("message", {}).get("content")
            if isinstance(content, list):
                content = " ".join(c.get("text", "") for c in content if isinstance(c, dict))
            return first_line(content)
    return ""


def codex_title(entry):
    home, sid = Path(entry["home"]), entry["id"]
    index = home / "session_index.jsonl"
    if index.exists():
        for line in index.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            if d.get("id") == sid and d.get("thread_name"):
                return first_line(d["thread_name"])
    f = codex_files(home).get(sid)
    last_user = ""  # codex exec에는 user_message가 없다: 첫 답 바로 앞의 user 글이 프롬프트다
    for line in f.read_text(encoding="utf-8").splitlines() if f else []:
        p = json.loads(line).get("payload", {})
        if not isinstance(p, dict):
            continue
        if p.get("type") == "user_message":
            return first_line(p.get("message", ""))
        if p.get("type") == "message" and p.get("role") == "user":
            last_user = " ".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict))
        elif p.get("type") == "message" and p.get("role") == "assistant" and last_user:
            return first_line(last_user)
    return first_line(last_user)


def title(entry, agy):
    try:
        if entry["harness"] == "claude":
            t = claude_title(entry["id"])
        elif entry["harness"] == "codex":
            t = codex_title(entry)
        else:
            t = first_line(agy.get(entry["id"], ""))
    except (OSError, ValueError):
        t = ""
    return t or entry["id"]


# ---- 지우기 ----

def delete(entry):
    harness, sid = entry["harness"], entry["id"]
    if harness == "claude":
        f = claude_file(sid)
        if f:
            f.unlink()
            shutil.rmtree(f.with_suffix(""), ignore_errors=True)
        return
    if harness == "codex":
        cmd, env = ["codex", "delete", "--force", sid], dict(os.environ, CODEX_HOME=entry["home"])
    else:
        cmd, env = ["agy", "conversations", "clean", "--yes", sid], None
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise DeleteError(str(e)) from e
    if r.returncode != 0:
        msg = [l for l in (r.stderr + r.stdout).splitlines() if l.strip() and not l.startswith("WARNING")]
        raise DeleteError(first_line(msg[-1]) if msg else f"종료 코드 {r.returncode}")
    if harness == "agy":  # clean은 대화만 지우고 brain/<id>(작업 폴더)를 남긴다(2026-12-17 확인)
        shutil.rmtree(agy_dir() / "brain" / sid, ignore_errors=True)


# ---- 명령 ----

def cmd_mark(a):
    home = str(codex_home(a.home)) if a.harness == "codex" else ""
    snap = {"harness": a.harness, "home": home,
            "ids": sorted(existing_ids(a.harness, Path(home) if home else None))}
    if a.harness == "claude":
        snap["uuid"] = str(uuid.uuid4())
    d = af_home() / "snaps"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{a.harness}-{uuid.uuid4().hex[:12]}.json"
    p.write_text(json.dumps(snap), encoding="utf-8")
    print(f"{p}\t{snap['uuid']}" if a.harness == "claude" else p)
    return 0


def cmd_record(a):
    p = Path(a.snap)
    snap = json.loads(p.read_text(encoding="utf-8"))
    harness, home = snap["harness"], snap["home"]
    if harness == "claude":
        new = [snap["uuid"]]
        if claude_file(snap["uuid"]) is None:
            print(f"없음: {snap['uuid']} (claude를 --session-id로 띄웠는지 본다)", file=sys.stderr)
    else:
        new = sorted(existing_ids(harness, Path(home) if home else None) - set(snap["ids"]))
    tag = "test" if os.environ.get("AGENTFLOW_SESSION_TAG") == "test" else "agentflow"
    now = datetime.datetime.now().isoformat(timespec="seconds")
    with locked():
        entries = read_ledger()
        known = {(e["harness"], e["id"]) for e in entries}
        entries += [{"harness": harness, "id": sid, "home": home, "project": os.path.abspath(a.project),
                     "stage": a.stage or "", "tag": tag, "name": a.name, "time": now}
                    for sid in new if (harness, sid) not in known]
        write_ledger(entries)
    p.unlink(missing_ok=True)
    print(f"기록: {len(new)}개")
    return 0


def matches(e, a):
    return ((not a.project or e["project"] == os.path.abspath(a.project))
            and (a.stage is None or e["stage"] == a.stage)
            and (not a.tag or e["tag"] == a.tag))


def selected(entries, a):
    """사라진 세션을 빼고 (남길 장부, 거르기에 맞는 줄 목록)을 돌려준다."""
    keep, picked = [], []
    for e in entries:
        if matches(e, a) and not exists(e):
            print(f"없음: {e['id']}", file=sys.stderr)
            continue
        keep.append(e)
        if matches(e, a):
            picked.append(e)
    return keep, picked


def cmd_list(a):
    with locked():
        entries, picked = selected(read_ledger(), a)
        write_ledger(entries)
    agy = agy_titles() if any(e["harness"] == "agy" for e in picked) else {}
    for i, e in enumerate(picked, 1):
        print(f"{i}\t{e['harness']}\t{e['time'][:16].replace('T', ' ')}\t{title(e, agy)}")
    return 0


def cmd_clean(a):
    keep_nums = {int(n) for n in a.keep.split(",") if n.strip()} if a.keep else set()
    failed = deleted = 0
    with locked():
        entries, picked = selected(read_ledger(), a)
        drop = set()
        for i, e in enumerate(picked, 1):
            if not a.forget and i not in keep_nums:
                try:
                    delete(e)
                except DeleteError as err:
                    print(f"실패: {e['id']} {err}", file=sys.stderr)
                    failed += 1
                    continue
                deleted += 1
            drop.add(id(e))
        write_ledger([e for e in entries if id(e) not in drop])
    print(f"지움: {deleted}개")
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sessions.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mark")
    m.add_argument("harness", choices=HARNESSES)
    m.add_argument("--home")
    r = sub.add_parser("record")
    r.add_argument("snap")
    r.add_argument("--project", required=True)
    r.add_argument("--stage")
    r.add_argument("--name", required=True)
    for name in ("list", "clean"):
        p = sub.add_parser(name)
        p.add_argument("--project")
        p.add_argument("--stage")
        p.add_argument("--tag", choices=("agentflow", "test"))
        if name == "clean":
            g = p.add_mutually_exclusive_group()
            g.add_argument("--keep")
            g.add_argument("--forget", action="store_true")
    a = ap.parse_args(argv)
    return {"mark": cmd_mark, "record": cmd_record, "list": cmd_list, "clean": cmd_clean}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
