"""agentflow·테스트가 띄운 claude·codex·agy 세션을 장부에 적고, 나열하고, 지운다.

판단은 하지 않는다. 무엇을 지울지는 사람이 제목을 보고 정한다(close·fix --issues·부탁).

쓰는 법:
  python3 sessions.py mark <claude|codex|agy> [--home <codex 홈>]
      띄우기 전에 지금 세션 목록을 찍어 두고 찍은 파일 경로를 찍는다.
      claude는 `<경로>\t<uuid>`를 찍는다. 그 uuid로 `claude --session-id <uuid>`를 띄운다.
  python3 sessions.py record <찍은 파일> --project <프로젝트> [--stage <단계>] --name <이름> [--cwd <폴더>]
      띄운 뒤(첫 턴이 끝난 뒤) 새로 생긴 세션을 장부에 적고 `기록: <n>개`를 찍는다. 그 아래에
      새로 적은 세션마다 `<id>\t<첫 메시지의 첫 줄>`을 찍는다(읽지 못하면 id를 한 번 더). 부른 쪽이
      자기가 띄운 것인지 알아보는 줄이라, list와 달리 하네스가 지은 제목을 쓰지 않는다.
      --cwd가 있으면 codex·agy는 작업 폴더가 다르거나 부모가 있는(서브에이전트) 것을 빼고 뺀 수를
      함께 찍는다. 알 수 없는 세션은 적는다.
      claude는 mark의 uuid만 적는다. 그 세션 파일이 없으면 stderr에 `없음: <uuid>`를 쓴다.
  python3 sessions.py list [--project P] [--stage S] [--tag agentflow|test]
      맞는 장부 줄을 `<번호>\t<하네스>\t<날짜 시각>\t<제목>`으로 찍는다. 이미 사라진 세션은
      장부에서 빼고 stderr에 `없음: <id>`를 쓴다. 찍은 줄이 있으면 끝에 `목록: <코드>`를 찍는다.
  python3 sessions.py clean [거르기] [--keep 1,3 | --forget] [--shown <코드>]
      list와 같은 번호로, --keep 번호를 빼고 지운다. 지운 줄과 남긴 줄은 장부에서 뺀다.
      --shown은 사람에게 보인 list의 코드다. 그 뒤로 세션이 생기거나 사라졌으면(번호가 밀린다)
      아무것도 지우거나 빼지 않고 1로 끝난다. 목록에 없는 --keep 번호도 그렇다.
      --forget은 지우지 않고 장부에서만 뺀다. 지우기 실패는 장부에 남기고 stderr에
      `실패: <id> <이유>`를 쓰고 1로 끝난다.
  오류(사용자 설정이 안 보이는 샌드박스, 쓸 수 없는 장부, 바뀐 목록)면 stderr에 `세션 오류: …`를 쓰고
  1로 끝난다.
  장부: $AGENTFLOW_HOME/sessions.jsonl(기본 ~/.agentflow). 태그는 AGENTFLOW_SESSION_TAG=test면
  test, 아니면 agentflow.
"""
import argparse
import contextlib
import datetime
import fcntl
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import uuid
from pathlib import Path
from urllib.parse import unquote, urlsplit

from user_home import Hidden, user_home

HARNESSES = ("claude", "codex", "agy")
TITLE_LEN = 80
CODEX_FILE = re.compile(r"^rollout-\d{4}-\d\d-\d\dT\d\d-\d\d-\d\d-(.+)\.jsonl$")
AGY_ROW = re.compile(r"^([0-9a-f-]{36})\s+\S+ \S+\s+\S+ \S+\s+\S+\s+(.*)$")


class DeleteError(Exception):
    pass


class SessionError(Exception):
    pass


def claude_dir():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def agy_dir():
    return Path(os.environ.get("AGENTFLOW_AGY_DIR") or Path.home() / ".gemini/antigravity-cli")


def codex_home(home):
    return Path(home or os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()


def ledger_path():
    return user_home() / "sessions.jsonl"


@contextlib.contextmanager
def writing(path):
    """샌드박스가 이 폴더를 읽기 전용으로 보여 줄 수 있다."""
    try:
        yield
    except OSError as e:
        raise SessionError(f"{path} cannot be written here ({e.strerror}); run it outside the sandbox") from e


@contextlib.contextmanager
def locked():
    path = user_home() / "sessions.lock"
    with writing(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        lock = open(path, "w")
    with lock:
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
    with writing(p):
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


# ---- 세션이 생긴 곳 ----

def session_origin(harness, sid, home):
    """(작업 폴더의 실제 경로, 부모가 있나). 알 수 없으면 None. 폴더만 읽지 못하면 경로가 None이다."""
    try:
        if harness == "codex":
            with codex_files(Path(home))[sid].open(encoding="utf-8") as f:
                first = json.loads(f.readline())
            if first["type"] != "session_meta":
                return None
            meta = first["payload"]
            parent = meta.get("thread_source") not in (None, "user")
            folder = real_folder(lambda: meta["cwd"])
        elif harness == "agy":
            db = (agy_dir() / "conversation_summaries.db").resolve().as_uri()
            # immutable=1은 쓰지 않는다: 방금 생긴 줄은 아직 WAL에만 있다
            with contextlib.closing(sqlite3.connect(db + "?mode=ro", uri=True)) as con:
                uris, parent = con.execute(
                    "SELECT workspace_uris, parent_conversation_id FROM conversation_summaries "
                    "WHERE conversation_id = ?", (sid,)).fetchone()
            parent = bool(parent)
            folder = real_folder(lambda: next(
                (unquote(u.path) for u in map(urlsplit, json.loads(uris)) if u.scheme == "file"), None))
        else:
            return None
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error):
        return None
    return folder, parent


def real_folder(read):
    """read()가 주는 폴더의 실제 경로. 적혀 있지 않거나 모양이 달라 읽지 못하면 None."""
    try:
        path = read()
        return None if path is None else os.path.realpath(path)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def started_in(harness, sid, home, cwd):
    """cwd에서 띄운 것인가. 아니라고 알 수 있을 때만 거짓이다."""
    origin = session_origin(harness, sid, home)
    if origin is None:
        return True
    folder, has_parent = origin
    return not has_parent and folder in (None, os.path.realpath(cwd))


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
    index = Path(entry["home"]) / "session_index.jsonl"
    if index.exists():
        for line in index.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            if d.get("id") == entry["id"] and d.get("thread_name"):
                return first_line(d["thread_name"])
    return codex_first_message(entry)


def codex_first_message(entry):
    f = codex_files(Path(entry["home"])).get(entry["id"])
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


def agy_first_message(sid):
    log = agy_dir() / "brain" / sid / ".system_generated/logs/transcript.jsonl"
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(line)
        except ValueError:      # 끊긴 줄
            continue
        if d.get("type") == "USER_INPUT":
            return first_line(str(d.get("content", "")).removeprefix("<USER_REQUEST>"))
    return ""


def first_message(entry):
    """세션의 첫 메시지. codex의 thread_name과 agy의 제목은 하네스가 지은 것이라(2026-12-23 확인) 맡긴 글과 다르다."""
    try:
        if entry["harness"] == "claude":
            t = claude_title(entry["id"])
        elif entry["harness"] == "codex":
            t = codex_first_message(entry)
        else:
            t = agy_first_message(entry["id"])
    except (OSError, ValueError, AttributeError, TypeError):      # 끊겼거나 모양이 다른 기록
        t = ""
    return t or entry["id"]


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
    p = user_home() / "snaps" / f"{a.harness}-{uuid.uuid4().hex[:12]}.json"
    with writing(p):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(snap), encoding="utf-8")
    print(f"{p}\t{snap['uuid']}" if a.harness == "claude" else p)
    return 0


def cmd_record(a):
    p = Path(a.snap)
    snap = json.loads(p.read_text(encoding="utf-8"))
    harness, home = snap["harness"], snap["home"]
    left_out = 0
    if harness == "claude":
        new = [snap["uuid"]]
        if claude_file(snap["uuid"]) is None:
            print(f"없음: {snap['uuid']} (claude를 --session-id로 띄웠는지 본다)", file=sys.stderr)
    else:
        new = sorted(existing_ids(harness, Path(home) if home else None) - set(snap["ids"]))
        if a.cwd:
            found = len(new)
            new = [sid for sid in new if started_in(harness, sid, home, a.cwd)]
            left_out = found - len(new)
    tag = "test" if os.environ.get("AGENTFLOW_SESSION_TAG") == "test" else "agentflow"
    now = datetime.datetime.now().isoformat(timespec="seconds")
    with locked():
        entries = read_ledger()
        known = {(e["harness"], e["id"]) for e in entries}
        added = [{"harness": harness, "id": sid, "home": home, "project": os.path.abspath(a.project),
                  "stage": a.stage or "", "tag": tag, "name": a.name, "time": now}
                 for sid in new if (harness, sid) not in known]
        write_ledger(entries + added)
    p.unlink(missing_ok=True)
    note = f" (다른 폴더나 서브에이전트 {left_out}개는 뺌)" if left_out else ""
    print(f"기록: {len(new)}개{note}")
    for e in added:
        print(f"{e['id']}\t{first_message(e)}")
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


def digest(picked):
    """보인 목록의 코드. 같은 세션이 같은 차례로 있을 때만 같다."""
    return hashlib.sha256("\n".join(f"{e['harness']} {e['id']}" for e in picked).encode()).hexdigest()[:8]


def cmd_list(a):
    with locked():
        entries, picked = selected(read_ledger(), a)
        write_ledger(entries)
    agy = agy_titles() if any(e["harness"] == "agy" for e in picked) else {}
    for i, e in enumerate(picked, 1):
        print(f"{i}\t{e['harness']}\t{e['time'][:16].replace('T', ' ')}\t{title(e, agy)}")
    if picked:
        print(f"목록: {digest(picked)}")
    return 0


def cmd_clean(a):
    keep = {n.strip() for n in (a.keep or "").split(",") if n.strip()}
    failed = deleted = 0
    with locked():
        entries, picked = selected(read_ledger(), a)
        if a.shown is not None and a.shown != digest(picked):
            raise SessionError("사람에게 보인 뒤로 목록이 바뀌었다. 아무것도 지우지 않았다. "
                               "list로 다시 보이고 다시 묻는다")
        wrong = keep - {str(i) for i in range(1, len(picked) + 1)}
        if wrong:
            raise SessionError(f"목록에 없는 번호다: {', '.join(sorted(wrong))}. 아무것도 지우지 않았다")
        write_ledger(entries)       # 장부에 쓸 수 없으면 지우기 전에 멈춘다
        drop = set()
        for i, e in enumerate(picked, 1):
            if not a.forget and str(i) not in keep:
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
    r.add_argument("--cwd")
    for name in ("list", "clean"):
        p = sub.add_parser(name)
        p.add_argument("--project")
        p.add_argument("--stage")
        p.add_argument("--tag", choices=("agentflow", "test"))
        if name == "clean":
            g = p.add_mutually_exclusive_group()
            g.add_argument("--keep")
            g.add_argument("--forget", action="store_true")
            p.add_argument("--shown")
    a = ap.parse_args(argv)
    try:
        user_home()  # 모든 명령이 장부를 쓴다. record가 찍은 파일(그 아래)을 읽기 전에 본다
        return {"mark": cmd_mark, "record": cmd_record, "list": cmd_list, "clean": cmd_clean}[a.cmd](a)
    except (Hidden, SessionError) as e:
        print(f"세션 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
