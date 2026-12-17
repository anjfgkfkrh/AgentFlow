"""역할·작업별 권한 파일을 하네스(Claude Code·agy·codex) 설정으로 바꾼다.

프로젝트의 `.agentflow/permissions/common.json`과 역할 파일(`worker.json`·`reviewer.json`), 브리프
`## 필요한 명령`을 합쳐 run이 Herdr로 띄우는 하위의 권한을 만든다.

쓰는 법: python3 permissions.py <init|build> <프로젝트> [역할 하네스 [--brief <brief.md>]]
  init:  없는 권한 파일을 플러그인 템플릿에서 복사하고 .gitignore에 생성 폴더 줄을 더한다
         (있는 것은 두고, 새로 만들거나 고친 파일의 프로젝트 기준 경로를 찍는다).
  build: init 뒤 합쳐서 만든다. claude·agy는 --settings 파일 경로, codex는 CODEX_HOME 경로를 찍는다.
  오류면 stderr에 `권한 오류: …`를 쓰고 1로 끝난다. run은 이때 멈추고 사람에게 묻는다.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROLES = ("worker", "reviewer")
HARNESSES = ("claude", "agy", "codex")
FILES = ("common.json",) + tuple(r + ".json" for r in ROLES)
TEMPLATES = Path(__file__).resolve().parents[1] / "permissions"
REL = Path(".agentflow") / "permissions"
IGNORE = (".agentflow/permissions/out/", ".agentflow/permissions/codex/")
SHAPE = {"commands": ("allow", "deny"), "read": ("deny",), "write": ("deny",), "network": ("allow", "deny")}
LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
HOST = re.compile(r"^(?:\*\*?\.)?(?:localhost|" + LABEL + r"(?:\." + LABEL + r")+)$")
BAD_CMD = re.compile(r"[*?|<>;&`$()\[\]{}\\\"']")
BAD_PATH = re.compile(r"[*?\[\]{}\\]")


class Bad(Exception):
    pass


def init(root):
    pdir = root / REL
    pdir.mkdir(parents=True, exist_ok=True)
    made = []
    for name in FILES:
        if not (pdir / name).exists():
            shutil.copyfile(TEMPLATES / name, pdir / name)
            made.append((REL / name).as_posix())
    gi = root / ".gitignore"
    text = gi.read_text(encoding="utf-8") if gi.is_file() else ""
    have = {l.strip() for l in text.splitlines()}
    missing = [l for l in IGNORE if l not in have]
    if missing:
        sep = "" if not text or text.endswith("\n") else "\n"
        gi.write_text(text + sep + "\n".join(missing) + "\n", encoding="utf-8")
        made.append(".gitignore")
    return made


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


def brief_items(path, title):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    items, inside = [], False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == "## " + title
        elif inside and line.strip().startswith("- "):
            c = line.strip()[2:].strip().strip("`").strip()
            if c and c not in ("없음", "(없음)"):
                items.append(c)
    return items


def brief_commands(path):
    return [words(c, "브리프 필요한 명령") for c in brief_items(path, "필요한 명령")]


def brief_hosts(path):
    return [host_of(h, "브리프 필요한 접속") for h in brief_items(path, "필요한 접속")]


def covers(d, a):
    return a[:len(d)] == d


def uniq(seq):
    return list(dict.fromkeys(seq))


def merge(root, role, brief=None):
    pdir = root / REL
    common, mine = load(pdir / "common.json"), load(pdir / f"{role}.json")
    lifted = [d for d in common["deny"] if d in mine["allow"]]
    deny = uniq([d for d in common["deny"] if d not in lifted] + mine["deny"])
    allow = uniq(common["allow"] + mine["allow"])
    for a in allow:
        for d in deny:
            if covers(d, a):
                raise Bad(f"allow `{' '.join(a)}`가 deny `{' '.join(d)}` 안에 있다. 하네스가 표현하지 못한다"
                          " (같은 항목이면 역할 파일에서만 common deny를 풀 수 있다)")
    for b in (brief_commands(brief) if brief else []):
        for d in deny:
            if covers(d, b):
                raise Bad(f"브리프 필요한 명령 `{' '.join(b)}`가 deny `{' '.join(d)}`에 걸린다."
                          " 브리프는 deny를 풀지 못한다. 필요하면 사람이 역할 파일에 넣는다")
        allow.append(b)
    write = uniq(common["write"] + mine["write"] + [REL.as_posix() + "/"])
    n_lifted = [d for d in common["net_deny"] if d in mine["net_allow"]]
    n_deny = uniq([d for d in common["net_deny"] if d not in n_lifted] + mine["net_deny"])
    n_allow = uniq(common["net_allow"] + mine["net_allow"])
    for a in n_allow:
        for d in n_deny:
            if host_covers(d, a):
                raise Bad(f"network allow `{a}`가 deny `{d}` 안에 있다. 하네스가 표현하지 못한다"
                          " (같은 항목이면 역할 파일에서만 common deny를 풀 수 있다)")
    for b in (brief_hosts(brief) if brief else []):
        for d in n_deny:
            if host_covers(d, b):
                raise Bad(f"브리프 필요한 접속 `{b}`가 network deny `{d}`에 걸린다."
                          " 브리프는 deny를 풀지 못한다. 필요하면 사람이 역할 파일에 넣는다")
        n_allow.append(b)
    return {"allow": uniq(allow), "deny": deny, "read": uniq(common["read"] + mine["read"]), "write": write,
            "net_allow": uniq(n_allow), "net_deny": n_deny}


def claude(m):
    def bash(w):
        c = " ".join(w)
        return [f"Bash({c})", f"Bash({c} *)"]

    def tool(t, p):
        return f"{t}(./{p}**)" if p.endswith("/") else f"{t}(./{p})"
    return {"permissions": {
        "allow": [r for a in m["allow"] for r in bash(a)],
        "deny": [r for d in m["deny"] for r in bash(d)]
        + [tool("Read", p) for p in m["read"]] + [tool("Edit", p) for p in m["write"]]}}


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
        + [f"read_file({ab(p)})" for p in m["read"]] + [f"write_file({ab(p)})" for p in m["write"]]}}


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
    """커밋 작성자를 읽게 사람의 git 설정을 연다(없으면 커밋이 작성자 없음으로 실패)."""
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


def codex(m, root, role):
    exe = shutil.which("codex")
    if not exe:
        raise Bad("codex 실행 파일을 찾지 못함")
    install = Path(os.path.realpath(exe)).parents[1]
    home = root / REL / "codex" / role
    (home / "rules").mkdir(parents=True, exist_ok=True)
    link = home / "auth.json"
    if not link.is_symlink() and not link.exists():
        link.symlink_to(codex_source() / "auth.json")
    paths = {".": "write", ".git": "write"}
    for p in m["write"]:
        paths[p.rstrip("/")] = "read"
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
             f'{json.dumps(str(TEMPLATES.parent))} = "read"',  # 플러그인: codex worker가 work/codex.md·SKILL.md를 읽는다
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
    if role == "worker":  # 작업 중 띄운 하네스 세션을 장부(~/.agentflow, 샌드박스 밖)에 적는다. 지우기(clean)는 열지 않는다
        script = str(Path(__file__).resolve().parent / "sessions.py")
        allow += [("python3", script, "mark"), ("python3", script, "record")]
    rules = [rule(a, "allow") for a in allow] + [rule(d, "forbidden") for d in m["deny"]]
    (home / "rules" / "agentflow.rules").write_text("\n".join(rules) + "\n", encoding="utf-8")
    return home


def build(root, role, harness, brief=None):
    init(root)
    m = merge(root, role, brief)
    if harness == "codex":
        return codex(m, root, role)
    out = root / REL / "out" / f"{harness}-{role}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = claude(m) if harness == "claude" else agy(m, root)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    usage = __doc__.strip().splitlines()[5]
    if len(argv) < 2 or argv[0] not in ("init", "build"):
        print(usage, file=sys.stderr)
        return 2
    root = Path(argv[1]).resolve()
    try:
        if argv[0] == "init":
            for name in init(root):
                print(name)
            return 0
        rest = argv[2:]
        brief = None
        if "--brief" in rest:
            i = rest.index("--brief")
            brief = rest[i + 1] if i + 1 < len(rest) else None
            rest = rest[:i] + rest[i + 2:]
        if len(rest) != 2 or rest[0] not in ROLES or rest[1] not in HARNESSES or ("--brief" in argv and not brief):
            print(usage, file=sys.stderr)
            return 2
        print(build(root, rest[0], rest[1], brief))
        return 0
    except Bad as e:
        print(f"권한 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
