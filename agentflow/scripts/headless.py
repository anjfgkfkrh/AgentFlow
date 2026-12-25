"""터미널 없이 하위 AI 세션을 띄우고, 도는지 보고, 결과를 읽고, 끝낸다.

판단은 하지 않는다. 언제 띄우고 무엇을 할지는 runtimes/headless.md를 읽은 메인이 정한다.

쓰는 법 (<rec>는 자리 기록 경로 work/<name>/<no>-<seat>.md):
  python3 headless.py start <rec> --cwd <프로젝트> --handover <파일> -- [NAME=value…] <명령…>
      파일의 글을 명령의 마지막 인자로 붙여 셸 없이 띄우고 <pid>를 찍는다. 이 명령이 끝나도 하위는 돈다.
      같은 <rec>의 하위가 running이나 not-seen이면 띄우지 않고 1로 끝난다.
  python3 headless.py status <rec>
      running | exited <code> | exited stopped | not-seen. not-seen은 "죽었다"가 아니다:
      샌드박스 안에서는 산 프로세스도 안 보인다.
  python3 headless.py result <rec>
      끝난 하위가 찍은 비어 있지 않은 마지막 줄. 종료 코드가 0이 아니거나 `<role>: <result>` 모양이
      아니면 그 줄과 .err의 끝을 stderr에 쓰고 1로 끝난다.
  python3 headless.py stop <rec>
      start가 만든 프로세스 묶음만 끈다. stopped | already-ended | not-ours(그 번호가 우리 것이라고 볼 수 없다).
      묶음 밖으로 나간 자손은 두고 stderr에 `left running: <pid> <명령>`으로 알린다.
  옆에 생기는 파일: <rec>.pid(`<pid>\\t<시작 표시>`), .out, .err, .exit(종료 코드나 stopped).
"""
import argparse
import contextlib
import fcntl
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

GRACE = 5            # 초. TERM 뒤 이만큼 기다리고 KILL을 보낸다
ERR_LINES = 20
ENV_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
RESULT_LINE = re.compile(r"[a-z0-9-]+: [a-z0-9-]+( [—-] .+)?")
PROC = Path("/proc")
NO_LIST = "cannot list processes (ps failed), so nothing can be said about the child"


def side(rec, name):
    return Path(f"{rec}.{name}")


def fail(message):
    print(message, file=sys.stderr)
    return 1


# ---- 프로세스 ----

def start_mark(pid):
    """그 번호를 물려받은 다른 프로그램과 가르는 표시. 없는 번호면 None. 글자 그대로 견준다."""
    if (PROC / "self/stat").exists():
        try:
            stat = (PROC / str(pid) / "stat").read_text(errors="replace")
        except OSError:
            return None
        return stat.rpartition(")")[2].split()[19]      # 22번째 칸, 부팅 뒤의 틱. 이름에 빈칸과 괄호가 있을 수 있다
    try:
        out = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True,
                             env={**os.environ, "LC_ALL": "C", "TZ": "UTC"}).stdout
    except OSError:
        return None
    return out.strip() or None


def processes():
    """보이는 프로세스 {pid: (ppid, pgid)}. 목록을 얻지 못하면 None: 아무것도 없다는 뜻이 아니다."""
    cmd = ["ps", "-A"]
    for key in ("pid", "ppid", "pgid", "stat"):
        cmd += ["-o", key + "="]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
    except OSError:
        return None
    if r.returncode:
        return None
    rows = [line.split() for line in r.stdout.splitlines()]
    return {int(c[0]): (int(c[1]), int(c[2])) for c in rows if not c[3].startswith("Z")}     # Z는 이미 끝난 것


def recorded(rec):
    """.pid에 적힌 (pid, 시작 표시). 번호를 적기 전에 끊겼으면 (0, "")."""
    pid, _, mark = side(rec, "pid").read_text(encoding="utf-8").strip().partition("\t")
    return (int(pid), mark) if pid.isdigit() else (0, "")


def outside(procs, leader):
    """leader의 묶음에서 나온 자손 가운데 그 묶음 밖에 있는 것: {pid: 시작 표시}."""
    found = {p for p, (_, group) in procs.items() if group == leader}
    while True:
        more = {p for p, (parent, _) in procs.items() if parent in found} - found
        if not more:
            return {p: start_mark(p) for p in found if p in procs and procs[p][1] != leader}
        found |= more


# ---- 명령 ----

def ended(rec):
    """.exit의 내용. 아직 없으면 None."""
    try:
        return side(rec, "exit").read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return None


@contextlib.contextmanager
def locked(rec):
    """같은 폴더의 start와 stop을 한 번에 하나씩. 폴더 자체를 잠가 파일이 더 생기지 않는다."""
    folder = os.open(os.path.dirname(rec), os.O_RDONLY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX)
        yield
    finally:
        os.close(folder)


def write_exit(rec, value):
    tmp = side(rec, "exit.tmp")
    tmp.write_text(f"{value}\n", encoding="utf-8")
    tmp.replace(side(rec, "exit"))


def state(rec):
    """status가 찍는 말. 이 <rec>로 띄운 적이 없으면 None."""
    code = ended(rec)
    if code is None:
        if not side(rec, "pid").exists():
            return None
        pid, mark = recorded(rec)
        procs = processes() or {}
        if pid in procs:
            if start_mark(pid) == mark:
                return "running"
        elif pid and any(group == pid for _, group in procs.values()):
            return "running"        # 지켜보던 프로세스만 죽고 하위는 남았다
        code = ended(rec)           # 보는 사이에 끝났을 수 있다
    return "not-seen" if code is None else f"exited {code}"


def cmd_start(rec, a, command):
    words = [i for i, w in enumerate(command) if not ENV_WORD.match(w)]
    if not words:
        return fail("no command after --")
    if not Path(a.cwd).is_dir():
        return fail(f"no such folder: {a.cwd}")
    try:
        handover = Path(a.handover).read_bytes()
    except OSError as e:
        return fail(f"cannot read the handover: {e}")
    if processes() is None:
        return fail(f"not started: {NO_LIST}")
    now = state(rec)
    if now in ("running", "not-seen"):
        return fail(f"not started: the last child of this record is {now}")
    for name in ("out", "err", "exit", "pid"):
        side(rec, name).unlink(missing_ok=True)
    try:
        side(rec, "pid").touch(exist_ok=False)      # 먼저 자리를 잡아, 여기서 끊겨도 또 띄우지 않는다
    except OSError as e:
        return fail(f"not started: {e}")
    try:
        with open(side(rec, "out"), "wb") as out, open(side(rec, "err"), "wb") as err:
            pid = subprocess.Popen(
                [sys.executable, os.path.abspath(__file__), "_run", rec, *command, os.fsdecode(handover)],
                cwd=a.cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True).pid
    except (OSError, ValueError) as e:              # 글이 너무 길거나 NUL이 있다
        side(rec, "pid").unlink(missing_ok=True)
        return fail(f"not started: {e}")
    mark = start_mark(pid)
    if not mark:                                    # 나중에 제 하위를 알아볼 수 없으므로 여기서 거둔다
        with contextlib.suppress(OSError):
            os.killpg(pid, signal.SIGKILL)
        side(rec, "pid").unlink()
        return fail(f"not started: cannot read when process {pid} began")
    side(rec, "pid").write_text(f"{pid}\t{mark}\n", encoding="utf-8")
    print(pid)
    return 0


def run_child(rec, command):
    """숨은 부명령 `_run`: 하위를 띄우고 기다렸다가 .exit를 쓴다."""
    first = next(i for i, w in enumerate(command) if not ENV_WORD.match(w))
    env = {**os.environ, **dict(w.split("=", 1) for w in command[:first])}
    try:
        code = subprocess.run(command[first:], env=env).returncode
    except OSError as e:
        print(f"cannot start {command[first]}: {e}", file=sys.stderr, flush=True)
        code = 127
    write_exit(rec, code)
    return 0


def cmd_status(rec):
    now = state(rec)
    if now is None:
        return fail(f"no child was started for {rec}")
    print(now)
    return 0


def cmd_result(rec):
    now = state(rec)
    if now is None:
        return fail(f"no child was started for {rec}")
    if not now.startswith("exited"):
        return fail(f"no result yet: {now}")
    read = lambda name: (side(rec, name).read_text(encoding="utf-8", errors="replace").splitlines()
                         if side(rec, name).exists() else [])
    line = next((l.strip() for l in reversed(read("out")) if l.strip()), "")
    if now == "exited 0" and RESULT_LINE.fullmatch(line):
        print(line)
        return 0
    return fail("\n".join([f"no result line ({now}). The last line was: {line}", *read("err")[-ERR_LINES:]]))


def cmd_stop(rec):
    now = state(rec)
    if now is None:
        return fail(f"no child was started for {rec}")
    if now.startswith("exited"):
        print("already-ended")
        return 0
    pid, mark = recorded(rec)
    procs = processes()
    if procs is None:
        return fail(NO_LIST)
    if pid not in procs or start_mark(pid) != mark:
        print("not-ours")
        return fail("the process that start wrote down is not visible here; from a sandbox, look again from outside")
    # 여기서 묶음이 우리 것임을 확인했다. 묶음에 하나라도 남아 있는 동안 그 번호는 다시 쓰이지 않는다
    others, begun, sent = outside(procs, pid), time.monotonic(), None
    while True:
        procs = processes()
        if procs is None:
            return fail(NO_LIST)
        if not any(group == pid for _, group in procs.values()):
            break
        waited = time.monotonic() - begun
        if waited > 2 * GRACE:
            return fail(f"still running: process group {pid}")
        sig = signal.SIGTERM if waited < GRACE else signal.SIGKILL
        if sent is None:
            others = {**outside(procs, pid), **others}      # 그 사이 부모를 잃은 것은 앞의 목록에만 있다
        if sig != sent:
            sent = sig
            try:
                os.killpg(pid, sig)
            except ProcessLookupError:
                pass
            except PermissionError as e:
                return fail(f"cannot stop {pid}: {e}")
        time.sleep(0.1)
    for p, was in others.items():
        if p in procs and was and start_mark(p) == was:
            try:
                args = subprocess.run(["ps", "-o", "args=", "-p", str(p)],
                                      capture_output=True, text=True, errors="replace").stdout
            except OSError:
                args = ""
            print(f"left running: {p} {args.strip()[:200]}", file=sys.stderr)
    if ended(rec) is not None:      # 끄기 직전에 스스로 끝났다
        print("already-ended")
        return 0
    write_exit(rec, "stopped")
    print("stopped")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["_run"]:
        return run_child(argv[1], argv[2:])
    # 하위 명령의 옵션을 argparse가 보지 않도록 먼저 가른다
    cut = argv.index("--") if "--" in argv else len(argv)
    argv, command = argv[:cut], argv[cut + 1:]
    ap = argparse.ArgumentParser(prog="headless.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "status", "result", "stop"):
        p = sub.add_parser(name)
        p.add_argument("rec")
        if name == "start":
            p.add_argument("--cwd", required=True)
            p.add_argument("--handover", required=True)
    a = ap.parse_args(argv)
    rec = os.path.abspath(a.rec)
    if not os.path.isdir(os.path.dirname(rec)):
        return fail(f"no such folder: {os.path.dirname(rec)}")
    if a.cmd in ("start", "stop"):
        with locked(rec):
            return cmd_start(rec, a, command) if a.cmd == "start" else cmd_stop(rec)
    return {"status": cmd_status, "result": cmd_result}[a.cmd](rec)


if __name__ == "__main__":
    sys.exit(main())
