"""역할·작업별 권한 파일을 하네스(Claude Code·agy·codex) 설정으로 바꾼다.

`common.json`과 역할 파일, 브리프(지시서)의 `## 필요한 명령`(`## commands needed`)·`## 필요한 접속`
(`## hosts needed`)을 합쳐 따로 띄우는 하위(Herdr, tmux, headless)의 권한을 만든다.

역할은 쉼표로 여럿 줄 수 있다. common.json과 역할 파일을 저마다 프로젝트 → 사용자($AGENTFLOW_HOME, 기본
~/.agentflow) → 플러그인에서 처음 찾은 하나로 읽는다. 단계 안에서는 `<역할>.json`이 먼저고, 없으면 implement는
worker.json, 나머지는 review.json, reviewer.json 차례다(worker·reviewer는 옛 명령이 프로젝트에 복사해 둔 이름). 프로젝트에 양식을 복사하지 않고 .gitignore도 고치지 않는다. 만드는 폴더 둘은 `.git/info/exclude`에
적는다. 여럿이면 허용은 합치고 하나라도 금지하면 금지다. 하위는 사용자 단계의 권한 파일도 고치지 못한다.
만들 파일이 git에 추적되고 있으면 덮어쓰지 않고 멈춘다. 어느 단계에도 역할 문서(roles/<역할>.md)나
권한 파일(<역할>.json)이 없으면 받지 않는다.

쓰는 법: python3 permissions.py build <프로젝트> 역할[,역할…] <claude|agy|codex> [--brief <brief.md>]…
  합쳐서 만든다. 이름은 역할을 `-`로 이은 것이다. --brief가 여럿이면 모두 더한다.
  claude·agy는 --settings 파일 경로, codex는 CODEX_HOME 경로를 찍는다.
  만드는 폴더나 파일이 링크면(auth.json 말고) 아무것도 쓰지 않고 멈춘다.
  오류면 stderr에 `권한 오류: …`를 쓰고 1로 끝난다. 부른 쪽은 이때 멈추고 사람에게 묻는다.
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from user_home import Hidden, user_home, visible

ROLE = re.compile(r"[a-z0-9-]+")
OLD_NAMES = ("worker", "reviewer")  # 옛 권한 파일의 이름. 파일은 읽지만 역할은 아니다
BLOCKS = ("flows", "roles", "methods", "runtimes")
HARNESSES = ("claude", "agy", "codex")
TEMPLATES = Path(__file__).resolve().parents[1] / "permissions"
REL = Path(".agentflow") / "permissions"
IGNORE = (".agentflow/permissions/out/", ".agentflow/permissions/codex/")
COMMANDS_TITLES = ("필요한 명령", "commands needed")
HOSTS_TITLES = ("필요한 접속", "hosts needed")
NONE = ("없음", "(없음)", "none", "(none)")
SHAPE = {"commands": ("allow", "deny"), "read": ("deny",), "write": ("deny",), "network": ("allow", "deny")}
LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
HOST = re.compile(r"^(?:\*\*?\.)?(?:localhost|" + LABEL + r"(?:\." + LABEL + r")+)$")
BAD_CMD = re.compile(r"[*?|<>;&`$()\[\]{}\\\"']")
BAD_PATH = re.compile(r"[*?\[\]{}\\]")


class Bad(Exception):
    pass


def written_home():
    """권한 파일에 적을 사용자 폴더. 적은 글은 `..`를 글자로 접을 수 있어, 마지막 `..`까지만 실제 자리로
    바꾼다. 그 뒤는 적힌 대로 두어야 링크 자리도 막는다."""
    parts = user_home().parts
    cut = max((i + 1 for i, p in enumerate(parts) if p == ".."), default=0)
    return Path(os.path.realpath(Path(*parts[:cut])), *parts[cut:]) if cut else Path(*parts)


def levels(root):
    """(단계 이름, 폴더). 앞이 먼저다. 폴더마다 permissions/와 roles/가 있다."""
    return ("프로젝트", root / ".agentflow"), ("사용자", user_home()), ("플러그인", TEMPLATES.parent)


def look(path, level, follow=False):
    """그 자리의 상태, 없으면 None. 볼 수 없으면 오류다(없는 것으로 보고 다음 단계로 넘어가면 사람이 적은
    금지가 조용히 빠진다). follow가 아니면 끊긴 링크도 있는 것이다."""
    if level == "사용자":
        visible(path.parent)
        visible(path)
    try:
        return os.stat(path, follow_symlinks=follow)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as e:
        raise Bad(f"{level} 단계 {path.name}: 있는지 볼 수 없음({e})")


def role_exists(root, role):
    """없는 이름(오타)이 review 권한으로 조용히 뜨지 않게 한다."""
    if role == "common" or role in OLD_NAMES:  # 그 이름의 파일이 있어도 역할이 아니다
        return False
    for level, d in levels(root):
        doc = look(d / "roles" / f"{role}.md", level, follow=True)
        if doc and stat.S_ISREG(doc.st_mode) or look(d / "permissions" / f"{role}.json", level):
            return True
    return False


def parse_roles(root, text):
    """역할 목록. 받을 수 없으면 None: 이름 모양이 틀림, 없는 역할."""
    roles = text.split(",")
    if any(not ROLE.fullmatch(r) or not role_exists(root, r) for r in roles):
        return None
    return uniq(roles)


def files_of(role):
    """한 단계 안에서 그 역할의 권한 파일을 찾는 이름 순서."""
    rest = ("worker.json",) if role == "implement" else ("review.json", "reviewer.json")
    return uniq((f"{role}.json", *rest))


def find_load(root, *names):
    """단계마다 names 순서로 보아 처음 있는 파일을 읽는다. 읽지 못하면 다음 단계로 넘어가지 않고 오류다."""
    for level, d in levels(root):
        for name in names:
            if look(d / "permissions" / name, level):
                try:
                    return load(d / "permissions" / name)
                except Bad as e:
                    raise Bad(f"{level} 단계 {e}")
    raise Bad(f"{names[0]}: 어느 단계에도 없음")


def git(root, *args):
    """(끝 값, 출력, 오류 글). 오류 글은 사람에게 보이기만 한다(경로가 섞이고 언어도 달라 판단에 쓰지 않는다)."""
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    except OSError as e:
        return 128, "", str(e)
    return p.returncode, p.stdout.rstrip("\n"), p.stderr.strip()


def gitignore_escape(path):
    return re.sub(r"([\\*?\[\]#!])", r"\\\1", path)


def in_repo(root):
    """git 저장소 안인가. git이 저장소를 거부해도(깨진 설정, 남의 소유) `.git`이 있으면 저장소로 본다.
    HEAD가 없는 빈 `.git` 폴더는 저장소가 아니다."""
    return git(root, "rev-parse", "--git-dir")[0] == 0 or any(
        (d / ".git").is_file() or look(d / ".git" / "HEAD", "프로젝트") for d in (root, *root.parents))


def refuse_tracked(root, dest):
    """이미 추적되는 파일은 exclude가 막지 못한다. 덮어쓰면 하위의 커밋에 섞이므로 멈춘다."""
    if not shutil.which("git") or not in_repo(root):
        return
    rc, tracked, err = git(root, "--literal-pathspecs", "ls-files", "--", dest.as_posix())
    if rc:
        raise Bad(f"`{dest.as_posix()}`가 git에 추적되는지 알 수 없어 만들지 않는다(git: {err})")
    if tracked:
        raise Bad(f"`{dest.as_posix()}`가 git에 추적되고 있어 덮어쓰지 않는다."
                  f" `git rm --cached -r {dest.as_posix()}`로 추적을 풀고 다시 부른다")


def refuse_links(root, dest):
    """만드는 폴더나 파일이 링크면 바깥에 있는 사람의 설정을 덮어쓴다. 아무것도 쓰기 전에 모두 본다.
    `.agentflow` 폴더 자체를 링크로 둔 것은 사람이 고른 자리라 보지 않는다. auth.json은 일부러 링크한다."""
    parts = dest.relative_to(REL).parts
    made = [REL.joinpath(*parts[:i]) for i in range(1, len(parts) + 1)]
    if parts[0] == "codex":
        made += [dest / "config.toml", dest / "rules", dest / "rules/agentflow.rules"]
    for path in made:
        if (root / path).is_symlink():
            raise Bad(f"`{root / path}`가 링크다. 그 너머를 덮어쓰게 되므로 아무것도 만들지 않았다."
                      " 링크를 치우고 다시 부른다")


def exclude_outputs(root, name):
    """만드는 폴더 둘을 `.git/info/exclude`에 적는다(이미 무시되면 두고, git 저장소가 아니면 건너뛴다)."""
    rc, where, _ = git(root, "rev-parse", "--git-path", "info/exclude")
    if rc:
        return
    path = root / where
    text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    # 줄은 저장소 맨 위 기준이라, 프로젝트가 저장소의 하위 폴더면 그 앞 폴더를 붙인다
    prefix = gitignore_escape(git(root, "rev-parse", "--show-prefix")[1])
    # 실제로 만드는 파일마다 묻는다. 하나라도 무시되지 않으면 폴더 줄이 필요하다
    made = {IGNORE[0]: (f"claude-{name}.json", f"agy-{name}.json"),
            IGNORE[1]: (f"{name}/auth.json", f"{name}/config.toml", f"{name}/rules/agentflow.rules")}
    missing = [prefix + l for l in IGNORE if prefix + l not in text.splitlines()
               and any(git(root, "check-ignore", "-q", l + f)[0] == 1 for f in made[l])]
    if missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(("" if not text or text.endswith("\n") else "\n") + "\n".join(missing) + "\n")


def words(cmd, where):
    if not isinstance(cmd, str) or not cmd.strip() or BAD_CMD.search(cmd):
        raise Bad(f"{where}: 명령 {cmd!r}는 앞 단어만 적는다(*·정규식·셸 기호 없이)")
    return tuple(cmd.split())


def path_of(p, where):
    if (not isinstance(p, str) or not p.strip() or p.startswith("/") or p.startswith("~")
            or BAD_PATH.search(p) or ".." in Path(p).parts):
        raise Bad(f"{where}: 경로 {p!r}는 프로젝트 루트 기준의 정확한 파일·폴더만 적는다(/로 시작·..·* 없이)")
    return p


def host_of(h, where):
    if not isinstance(h, str) or not HOST.match(h.strip()):
        raise Bad(f"{where}: 접속 {h!r}는 호스트만 적는다(https://·경로·포트 없이, 하위 도메인은 *.·**.만)")
    return h.strip().lower()


def split_host(h):
    """(기준 호스트, 범위): exact는 그 호스트만, sub는 하위만(*.), both는 둘 다(**.)."""
    if h.startswith("**."):
        return h[3:], "both"
    if h.startswith("*."):
        return h[2:], "sub"
    return h, "exact"


def host_covers(d, a):
    """deny d가 allow a의 모든 호스트를 덮는가."""
    db, dm = split_host(d)
    ab, am = split_host(a)
    under = ab.endswith("." + db)
    if dm == "exact":
        return am == "exact" and ab == db
    if dm == "sub":
        return under or (am == "sub" and ab == db)
    return under or ab == db


def load(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Bad(f"{path.name}: 읽지 못함({e})")
    if not isinstance(data, dict):
        raise Bad(f"{path.name}: JSON 객체가 아님")
    out = {"allow": [], "deny": [], "read": [], "write": [], "net_allow": [], "net_deny": []}
    for key, val in data.items():
        if key not in SHAPE or not isinstance(val, dict):
            raise Bad(f"{path.name}: 모르는 칸 {key!r}(commands·read·write만)")
        for sub, items in val.items():
            if sub not in SHAPE[key] or not isinstance(items, list):
                raise Bad(f"{path.name}: {key}.{sub}는 쓸 수 없음({key}: {'·'.join(SHAPE[key])}, 목록)")
            where = f"{path.name} {key}.{sub}"
            if key == "commands":
                out[sub] += [words(c, where) for c in items]
            elif key == "network":
                out["net_" + sub] += [host_of(h, where) for h in items]
            else:
                out[key] += [path_of(p, where) for p in items]
    return out


def brief_items(path, titles):
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise Bad(f"브리프 {path}: 읽지 못함({e})")
    items, inside = [], False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip().lower() in ["## " + t for t in titles]
        elif inside and line.strip().startswith("- "):
            c = line.strip()[2:].strip().strip("`").strip()
            if c and c.lower() not in NONE:
                items.append(c)
    return items


def brief_commands(path):
    return [words(c, "브리프 필요한 명령") for c in brief_items(path, COMMANDS_TITLES)]


def brief_hosts(path):
    return [host_of(h, "브리프 필요한 접속") for h in brief_items(path, HOSTS_TITLES)]


def covers(d, a):
    return a[:len(d)] == d


def uniq(seq):
    return list(dict.fromkeys(seq))


def merge_files(common, mine):
    """common과 역할 파일 하나를 합친다. 역할 파일이 같은 항목을 허용하면 common deny가 풀린다."""
    lifted = [d for d in common["deny"] if d in mine["allow"]]
    deny = uniq([d for d in common["deny"] if d not in lifted] + mine["deny"])
    allow = uniq(common["allow"] + mine["allow"])
    for a in allow:
        for d in deny:
            if covers(d, a):
                raise Bad(f"allow `{' '.join(a)}`가 deny `{' '.join(d)}` 안에 있다. 하네스가 표현하지 못한다"
                          " (같은 항목이면 역할 파일에서만 common deny를 풀 수 있다)")
    n_lifted = [d for d in common["net_deny"] if d in mine["net_allow"]]
    n_deny = uniq([d for d in common["net_deny"] if d not in n_lifted] + mine["net_deny"])
    n_allow = uniq(common["net_allow"] + mine["net_allow"])
    for a in n_allow:
        for d in n_deny:
            if host_covers(d, a):
                raise Bad(f"network allow `{a}`가 deny `{d}` 안에 있다. 하네스가 표현하지 못한다"
                          " (같은 항목이면 역할 파일에서만 common deny를 풀 수 있다)")
    return {"allow": allow, "deny": deny, "read": uniq(common["read"] + mine["read"]),
            "write": uniq(common["write"] + mine["write"] + [REL.as_posix() + "/"]),
            "net_allow": n_allow, "net_deny": n_deny}


def add_brief(m, brief):
    """브리프의 명령·접속을 허용에 더한다. deny는 풀지 못한다."""
    for b in brief_commands(brief):
        for d in m["deny"]:
            if covers(d, b):
                raise Bad(f"브리프 필요한 명령 `{' '.join(b)}`가 deny `{' '.join(d)}`에 걸린다."
                          " 브리프는 deny를 풀지 못한다. 필요하면 사람이 역할 파일에 넣는다")
        m["allow"].append(b)
    for b in brief_hosts(brief):
        for d in m["net_deny"]:
            if host_covers(d, b):
                raise Bad(f"브리프 필요한 접속 `{b}`가 network deny `{d}`에 걸린다."
                          " 브리프는 deny를 풀지 못한다. 필요하면 사람이 역할 파일에 넣는다")
        m["net_allow"].append(b)
    return {**m, "allow": uniq(m["allow"]), "net_allow": uniq(m["net_allow"])}


def add_briefs(m, briefs):
    for brief in filter(None, briefs):
        m = add_brief(m, brief)
    return m


def merge_roles(root, roles, *briefs):
    """역할마다 따로 합친 뒤, 하나라도 금지한 것은 금지하고 남은 허용만 합친다."""
    common = find_load(root, "common.json")
    parts = [merge_files(common, find_load(root, *files_of(r))) for r in roles]
    m = {key: uniq(x for p in parts for x in p[key]) for key in parts[0]}
    m["allow"] = [a for a in m["allow"] if not any(covers(d, a) for d in m["deny"])]
    m["net_allow"] = [a for a in m["net_allow"] if not any(host_covers(d, a) for d in m["net_deny"])]
    # 사용자 단계의 권한 파일도 읽으므로 하위가 고치지 못하게 한다(링크면 실제 자리도)
    user = written_home() / "permissions"
    m["write_abs"] = uniq([str(user), os.path.realpath(user)])
    return add_briefs(m, briefs)


def claude(m):
    def bash(w):
        c = " ".join(w)
        return [f"Bash({c})", f"Bash({c} *)"]

    def tool(t, p):
        return f"{t}(./{p}**)" if p.endswith("/") else f"{t}(./{p})"
    return {"permissions": {
        "allow": [r for a in m["allow"] for r in bash(a)],
        "deny": [r for d in m["deny"] for r in bash(d)]
        + [tool("Read", p) for p in m["read"]] + [tool("Edit", p) for p in m["write"]]
        + [f"Edit(/{gitignore_escape(p)}/**)" for p in m.get("write_abs", ())]}}  # `//`로 시작하면 절대 경로


def agy(m, root):
    def ab(p):
        return f"{root}/{p.rstrip('/')}"

    def url(h):  # agy read_url은 그 호스트와 하위 도메인을 함께 연다(2026-12-05 실측)
        return f"read_url({split_host(h)[0]})"
    for a in m["net_allow"]:
        for d in m["net_deny"]:
            hb, db = split_host(a)[0], split_host(d)[0]
            if hb == db or hb.endswith("." + db):
                raise Bad(f"agy는 접속 deny `{d}`를 하위 도메인까지 걸어 allow `{a}`를 표현하지 못한다")
    return {"permissions": {
        "allow": [f"command({' '.join(a)})" for a in m["allow"]] + uniq(url(h) for h in m["net_allow"]),
        "deny": [f"command({' '.join(d)})" for d in m["deny"]] + uniq(url(h) for h in m["net_deny"])
        + [f"read_file({ab(p)})" for p in m["read"]] + [f"write_file({ab(p)})" for p in m["write"]]
        + [f"write_file({p})" for p in m.get("write_abs", ())]}}


def codex_source():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def trusted(root):
    cfg = codex_source() / "config.toml"
    if not cfg.is_file():
        return False
    text = cfg.read_text(encoding="utf-8")
    m = re.search(r'^\[projects\."' + re.escape(str(root)) + r'"\]\s*\n((?:[^\[\n].*\n?)*)', text, re.M)
    return bool(m and re.search(r'^trust_level\s*=\s*"trusted"', m.group(1), re.M))


def git_config():
    """커밋 작성자를 읽게 사람의 git 설정을 연다(없으면 커밋이 작성자 없음으로 실패, 2026-12-05)."""
    home = Path.home()
    xdg = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "git"
    return [p for p in (home / ".gitconfig", xdg) if p.exists()]


def node_install():
    """node 설치 폴더(nvm 등 사람 홈 아래)를 읽게 연다. allow 밖 node·pnpm은 샌드박스 안에서 돈다
    (없으면 nvm의 pnpm이 127, 2026-12-11)."""
    exe = shutil.which("node")
    return [Path(os.path.realpath(exe)).parents[1]] if exe else []


def resolv():
    """transparent_tcp는 /etc/resolv.conf를 읽어야 선다(2026-12-05 실측). 링크 대상 폴더도 연다."""
    real = Path(os.path.realpath("/etc/resolv.conf"))
    return uniq([Path("/etc")] + ([real.parent] if not str(real).startswith("/etc/") else []))


def kept_projects(cfg):
    """사람이 그 codex 홈에서 넘긴 신뢰 창의 기록([projects.…] 칸)은 다시 만들 때도 남긴다."""
    if not cfg.is_file():
        return []
    blocks, cur = [], None
    for line in cfg.read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            cur = [line] if line.startswith("[projects.") else None
            if cur is not None:
                blocks.append(cur)
        elif cur is not None and line.strip():
            cur.append(line)
    return blocks


def codex(m, root, name, records, readable=()):
    """records: 세션 장부에 적는 명령을 연다. readable: 더 읽게 할 폴더."""
    exe = shutil.which("codex")
    if not exe:
        raise Bad("codex 실행 파일을 찾지 못함")
    install = Path(os.path.realpath(exe)).parents[1]
    home = root / REL / "codex" / name
    (home / "rules").mkdir(parents=True, exist_ok=True)
    link = home / "auth.json"
    if not link.is_symlink() and not link.exists():
        link.symlink_to(codex_source() / "auth.json")
    paths = {".": "write", ".git": "write"}
    for p in m["write"]:
        paths[p.rstrip("/")] = "read"
    outside = []
    for p in m.get("write_abs", ()):  # 샌드박스가 쓰기로 여는 곳(작업 폴더, /tmp) 안이면 읽기로 되돌린다
        if p != os.path.realpath(p):
            continue
        if Path(p).is_relative_to(root):
            paths[Path(p).relative_to(root).as_posix()] = "read"
        elif Path(p).is_relative_to("/tmp"):
            outside.append(p)
    # 읽기 deny(m["read"])는 넣지 않는다. 파일 deny가 하나라도 있으면 allow 명령도 샌드박스 안에서 돌아
    # (2026-12-11 실측, codex 0.177.1) pnpm·ssh 같은 allow 명령이 사람 셸처럼 돌지 못한다. 사람이 고른 쪽.
    net = bool(m["net_allow"])
    lines = ['approval_policy = "on-request"', 'approvals_reviewer = "auto_review"',
             'default_permissions = "agentflow"', ""]
    if net:
        lines += ["[features]", "network_proxy = true", ""]
    lines += ["[permissions.agentflow.filesystem]",
             '":minimal" = "read"', '"/tmp" = "write"',  # 없으면 샌드박스에 /tmp가 없어 mkdtemp가 ENOENT(2026-12-11)
             f'{json.dumps(str(install))} = "read"', f'{json.dumps(str(home))} = "read"',
             f'{json.dumps(str(TEMPLATES.parent))} = "read"',  # 플러그인: 하위가 역할·방식 문서를 읽는다
             *[f'{json.dumps(str(d))} = "read"' for d in [*outside, *readable]],
             *[f'{json.dumps(str(g))} = "read"' for g in git_config()],
             *[f'{json.dumps(str(n))} = "read"' for n in node_install()],
             *([f'{json.dumps(str(r))} = "read"' for r in resolv()] if net else []),
             "", '[permissions.agentflow.filesystem.":workspace_roots"]']
    lines += [f"{json.dumps(p)} = {json.dumps(v)}" for p, v in paths.items()]
    if net:
        # 직접 TCP(소켓·DB 드라이버)도 프록시로 넘겨 허용 목록을 건다. 샌드박스 안 localhost는 사람 컴퓨터가 아니다.
        lines += ["", "[permissions.agentflow.network]", "enabled = true", "transparent_tcp = true",
                  "", "[permissions.agentflow.network.domains]"]
        lines += [f"{json.dumps(h)} = \"allow\"" for h in m["net_allow"]]
        lines += [f"{json.dumps(h)} = \"deny\"" for h in m["net_deny"]]
    kept = kept_projects(home / "config.toml")
    for block in kept:
        lines += [""] + block
    mine = f"[projects.{json.dumps(str(root))}]"
    if trusted(root) and not any(b[0] == mine for b in kept):  # 사람이 기본 codex에서 이미 신뢰한 프로젝트
        lines += ["", mine, 'trust_level = "trusted"']
    (home / "config.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def rule(w, decision):
        return f"prefix_rule(pattern = {json.dumps(list(w), ensure_ascii=False)}, decision = \"{decision}\")"
    allow = list(m["allow"])
    if records:  # 작업 중 띄운 하네스 세션을 장부(~/.agentflow, 샌드박스 밖)에 적는다. 지우기(clean)는 열지 않는다
        script = str(Path(__file__).resolve().parent / "sessions.py")
        allow += [("python3", script, "mark"), ("python3", script, "record")]
    rules = [rule(a, "allow") for a in allow] + [rule(d, "forbidden") for d in m["deny"]]
    (home / "rules" / "agentflow.rules").write_text("\n".join(rules) + "\n", encoding="utf-8")
    return home


def build(root, roles, harness, briefs=()):
    name = "-".join(roles)
    dest = REL / "codex" / name if harness == "codex" else REL / "out" / f"{harness}-{name}.json"
    refuse_links(root, dest)
    if not root.is_dir():  # 경로 오타로 새 폴더를 만들지 않는다
        raise Bad(f"프로젝트 폴더가 없음: {root}")
    m = merge_roles(root, roles, *briefs)
    refuse_tracked(root, dest)
    exclude_outputs(root, name)
    if harness == "codex":
        blocks = [visible(written_home() / kind) for kind in BLOCKS]  # 맡기는 글이 가리키는 사용자 단계 블록
        return codex(m, root, name, records="implement" in roles, readable=[d for d in blocks if d.is_dir()])
    out = root / dest
    out.parent.mkdir(parents=True, exist_ok=True)
    data = claude(m) if harness == "claude" else agy(m, root)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    usage = next(l for l in __doc__.splitlines() if l.startswith("쓰는 법:"))
    if len(argv) < 2 or argv[0] != "build":
        print(usage, file=sys.stderr)
        return 2
    root = Path(argv[1]).resolve()
    try:
        rest = argv[2:]
        briefs = []
        while "--brief" in rest:
            i = rest.index("--brief")
            briefs.append(rest[i + 1] if i + 1 < len(rest) else None)
            rest = rest[:i] + rest[i + 2:]
        roles = parse_roles(root, rest[0]) if len(rest) == 2 else None
        if not roles or rest[1] not in HARNESSES or not all(briefs):
            print(usage, file=sys.stderr)
            return 2
        print(build(root, roles, rest[1], briefs))
        return 0
    except (Bad, Hidden) as e:
        print(f"권한 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
