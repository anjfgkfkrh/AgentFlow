"""블록을 세 단계(project → user → base)에서 찾고, 형식을 검사하고, 목록을 보인다.

정해진 계산만 한다: 찾기, 형식 검사, 블록 목록, 목록 보기. 흐름을 계산하지 않는다(무엇을 붙일지는 메인이 판단한다).

단계 폴더: project = <프로젝트>/.agentflow/, user = $AGENTFLOW_HOME(기본 ~/.agentflow, 없으면 건너뜀),
base = 플러그인 폴더. 블록은 flows/<이름>.md, roles/<이름>.md, methods/<역할>/<방식>.md,
runtimes/<이름>.md, 기록 양식 roles/templates/<이름>.md(종류 templates, 찾기만 하고 검사하지 않음)이고,
같은 (종류, 이름)이면 먼저 찾은 단계를 쓴다. 내용이 `disabled` 한 줄이면 뺀 블록이다.
그 밖의 파일(config.json, models.json, permissions/, agents-sync.md 등)은 보지 않는다.
아래 단계의 블록을 덮어쓴 블록은 첫 `## ` 앞에 `based-on: <단계> <원본 파일 sha256 앞 12자리>`를 적는다.
원본이 달라졌으면 `changed`, 없어졌거나 disabled면 `gone`, 덮어썼는데 줄이 없으면 `unknown`이다.
원본이 있지만 읽지 못해 견줄 수 없으면 바뀌었다고 하지 않고 `unknown`이다(list에만 나온다).
알림이지 검사 오류가 아니다(형식이 틀린 줄만 오류). 프로젝트 단계 블록은 점 폴더로 시작하는 프로젝트 안
상대 경로(`.x/…`, `./.x/…`, `..` 없음)를 가리킬 수 있다(그 경로 속 이름은 하네스 이름으로 보지 않는다).

쓰는 법:
  python3 check_blocks.py check [<프로젝트>]
      오류를 `<경로>: <이유>`로 한 줄씩 찍고 1로 끝난다. 없으면 `ok`를 찍고 0. 프로젝트가 없으면 base만 본다.
  python3 check_blocks.py paths <프로젝트>
      쓰이는 블록(disabled 제외)을 `<종류>\t<이름>\t<단계>\t<경로>`로 찍는다.
  python3 check_blocks.py flows <프로젝트>
      흐름을 `<이름>\t<단계>\t<when>`으로 찍는다.
  python3 check_blocks.py catalog <프로젝트>
      쓰이는 역할과 방식을 `<종류>\t<이름>\t<단계>\t<when>`으로 찍는다(when이 없으면 `-`).
  python3 check_blocks.py config <프로젝트>
      세 단계 config.json을 키마다 먼저 찾은 값으로 합친 JSON을 찍는다. 있는데 읽지 못하는 것이 있으면 멈춘다.
  python3 check_blocks.py recommends <프로젝트>
      `recommend-at-start:` 줄이 있는 역할(disabled 제외)을 `<역할>\t<경로>\t<조건>`으로 찍는다.
      길이나 흐름에서 뺀 역할도 찍는다(시작할 때 모든 추천 조건을 보게).
  python3 check_blocks.py based-on <프로젝트> <flows|roles|methods|runtimes> <이름> [project|user]
      블록을 쓸 단계(기본 project) 아래에서 처음 만나는 disabled 아닌 블록의 `based-on:` 줄을 찍는다.
  python3 check_blocks.py stale <프로젝트>
      쓰이는 블록 가운데 원본이 달라진 것만 `<종류>\t<이름>\t<단계>\t<changed|gone>\t<원본 경로 또는 ->`로
      찍는다. 없으면 아무것도 찍지 않는다.
  python3 check_blocks.py list <프로젝트>
      블록 `<종류>\t<이름>\t<단계>\t<덧붙임>`(덧붙임은 `overrides <단계,…>`·`disabled`·빈칸),
      `stale\t` + stale의 줄(`unknown`도 나온다. 원본 경로는 지금 아래 단계에서 처음 만나는 블록),
      `config\t<키>\t<단계>\t<JSON 값>`
      (`api-cost-limit`이 어느 단계에도 없으면 `config\tapi-cost-limit\t-\tnone`),
      `models\t<자리>\t<단계>\t<L1 첫 후보 모델 effort>`(후보가 없으면 `none`),
      감사 기록이 있으면 `audit\tproject <a>/<b>, all <c>/<d>`, when이 없는 역할은 `! <경로>: no when:`,
      모델 설정이 깨졌으면 `! models: …`, 끝에 검사 오류 `! <오류>`를 찍는다.
  쓰는 법이 틀리면 stderr에 `블록 오류: …`를 쓰고 1로 끝난다.
  샌드박스가 사용자 설정이나 그 안의 링크가 가리키는 곳을 가려도 `블록 오류: …`로 멈춘다(프로젝트를 받는 명령). 샌드박스 밖에서 다시 돌린다.
"""
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

import audit
import models
from user_home import Hidden, read_setting, user_home, visible

PLUGIN = Path(__file__).resolve().parents[1]
KINDS = ("flows", "roles", "methods", "runtimes", "templates")
LEVELS = ("project", "user", "base")  # 앞이 먼저 찾는 단계
ROLE_FIELDS = ("does", "reads", "leaves", "results")
COMMON_RESULTS = {"blocked", "question"}
HARNESSES = ("claude", "codex", "agy", "antigravity", "gemini", "herdr", "orca", "tmux")
HARNESS_RE = re.compile(r"(?<![a-z0-9_])(" + "|".join(HARNESSES) + r")(?![a-z0-9_])", re.I | re.A)
KEY_RE = re.compile(r"^([a-z][a-z0-9-]*):[ \t]*(.*)$")
RESULT_RE = re.compile(r"^[a-z0-9-]+$")
BACKTICK_RE = re.compile(r"`([\w-]+)`")
BASED_ON_RE = re.compile(r"^(user|base) [0-9a-f]{12}$")
TOKEN_RE = re.compile(r"""[^\s`'"()\[\]<>]+""")
DOT_PATH_RE = re.compile(r"(?:\./)?\.[\w-]+/[\w./-]+")


class BlockError(Exception):
    pass


class Entry(NamedTuple):
    level: str
    path: Path
    disabled: bool
    shadows: list


class Cell(NamedTuple):
    seat: str | None
    roles: list
    branches: list


class Flow(NamedTuple):
    when: str
    cells: list
    methods: list


def levels(project: Path | None, base: Path = PLUGIN) -> list:
    if project is None:
        return [("base", Path(base))]
    out = [("project", Path(project) / ".agentflow")]
    user = user_home()
    if user.is_dir():
        out.append(("user", user))
    out.append(("base", Path(base)))
    return out


def _scan(d: Path):
    """한 단계 폴더의 블록을 (종류, 이름, 경로)로 낸다."""
    for kind in ("flows", "roles", "runtimes"):
        for p in sorted((d / kind).glob("*.md")):
            if p.is_file():
                yield kind, p.stem, p
    for p in sorted((d / "methods").glob("*/*.md")):
        if p.is_file():
            yield "methods", f"{p.parent.name}/{p.stem}", p
    for p in sorted((d / "roles" / "templates").glob("*.md")):
        if p.is_file():
            yield "templates", p.stem, p


def _refuse_hidden(d: Path) -> None:
    """사용자 단계의 블록 폴더나 파일이 안 보이는 곳으로 가는 링크면 멈춘다. _scan에는 없는 것으로 보인다."""
    for folder in ("flows", "roles", "runtimes", "methods", "roles/templates"):
        visible(d / folder)
    for pattern in ("flows/*.md", "roles/*.md", "runtimes/*.md", "methods/*", "methods/*/*.md", "roles/templates/*.md"):
        for path in d.glob(pattern):
            visible(path)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise BlockError(f"{path}: unreadable: {e}")


def _disabled(path: Path) -> bool:
    try:
        return _read(path).strip() == "disabled"
    except BlockError:
        return False  # 읽지 못한 것은 check가 알린다


def resolve(project: Path | None, base: Path = PLUGIN) -> dict:
    found = {}
    for level, d in levels(project, base):
        if level == "user":
            _refuse_hidden(d)
        for kind, name, path in _scan(d):
            key = (kind, name)
            if key in found:
                found[key].shadows.append(level)
            else:
                found[key] = Entry(level, path, _disabled(path), [])
    return found


def _split(value: str) -> list:
    return [v.strip() for v in value.split("|") if v.strip()]


def _keys(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        m = KEY_RE.match(line)
        if m and m.group(1) not in out:
            out[m.group(1)] = m.group(2).strip()
    return out


def parse_role(text: str) -> dict:
    out = _keys(text)
    if "results" in out:
        out["results"] = _split(out["results"])
    return out


def parse_method(text: str) -> dict:
    lines = text.splitlines() + ["", ""]
    title = lines[0][2:].strip() if lines[0].startswith("# ") else ""
    m = KEY_RE.match(lines[1])
    when = m.group(2).strip() if m and m.group(1) == "when" else ""
    adds = _keys(text).get("adds-results", "")
    return {"title": title, "when": when, "adds-results": _split(adds)}


def _section(text: str, name: str):
    """`## <name>` 아래 줄들. 그 절이 없으면 None."""
    out = None
    for line in text.splitlines():
        if line.startswith("## "):
            if out is not None:
                break
            if line[3:].strip() == name:
                out = []
            continue
        if out is not None:
            out.append(line)
    return out


def _header(text: str, key: str):
    """첫 `## ` 앞의 `<key>:` 값. 그 줄이 없으면 None."""
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = KEY_RE.match(line)
        if m and m.group(1) == key:
            return m.group(2).strip()
    return None


def _header_when(text: str) -> str:
    return _header(text, "when") or ""


def _cell(text: str) -> Cell:
    text = re.sub(r"^for each [\w-]+:\s*", "", text.strip())
    if text.startswith("decide:") or text == "decide":
        return Cell(None, ["decide"], [])
    m = re.match(r"^([\w-]+):\s*(.+)$", text)
    if m:
        return Cell(m.group(1), [r.strip() for r in m.group(2).split(",") if r.strip()], [])
    return Cell(None, [text], [])


def _methods_section(lines: list) -> list:
    out = []
    for line in lines:
        m = re.match(r"^\s*-\s+([\w-]+):\s*(.*)$", line)
        if m:
            out += [(m.group(1), n) for n in BACKTICK_RE.findall(m.group(2))]
    return out


def parse_flow(text: str) -> Flow:
    cells = []
    for line in _section(text, "steps") or []:
        if re.match(r"^\d+\. ", line):
            cells.extend(_cell(c) for c in re.sub(r"^\d+\. ", "", line).split("→") if c.strip())
        elif cells and (m := re.match(r"^\s+-\s+([^\s→]+)[^→]*→", line)):
            cells[-1].branches.append(m.group(1))
    return Flow(_header_when(text), cells, _methods_section(_section(text, "methods") or []))


def _config_levels(project, base=PLUGIN) -> tuple:
    """({키: (값, 단계)}, [(JSON 객체가 아닌 config.json, 이유)], [(읽지 못한 config.json, 이유)])."""
    merged, bad, unreadable = {}, [], []
    for level, d in levels(project, base):
        path = d / "config.json"
        if level == "user":
            visible(path)
        try:
            text = read_setting(path)
            data = {} if text is None else json.loads(text)
        except OSError as e:
            unreadable.append((str(path), f"unreadable: {e}"))
            continue
        except ValueError:
            data = None
        if not isinstance(data, dict):
            bad.append((str(path), "bad json"))
            continue
        for k, v in data.items():
            merged.setdefault(k, (v, level))
    return merged, bad, unreadable


def merged_config(project: Path | None, base: Path = PLUGIN) -> dict:
    merged, _, unreadable = _config_levels(project, base)
    for path, reason in unreadable:     # 건너뛰면 사람이 정한 값 대신 기본값이 조용히 쓰인다
        raise BlockError(f"{path}: {reason}")
    return {k: v for k, (v, _) in merged.items()}


def _harness_names(text: str) -> list:
    seen = {m.lower() for m in HARNESS_RE.findall(text)}
    return [h for h in HARNESSES if h in seen]


def _without_project_paths(text: str) -> str:
    """점 폴더로 시작하는 프로젝트 안 상대 경로 낱말을 지운다. 밖을 가리킬 수 있는 경로는 남긴다."""
    def blank(m):
        path = m.group().rstrip(",;:!?")
        inside = DOT_PATH_RE.fullmatch(path) and ".." not in path.split("/")
        return " " if inside else m.group()
    return TOKEN_RE.sub(blank, text)


def _check_flow(text, found, role_results, err):
    if not _header_when(text):
        err("missing when:")
    if _section(text, "steps") is None:
        err("missing section: ## steps")
    flow = parse_flow(text)
    for cell in flow.cells:
        live = []
        for r in cell.roles:
            e = found.get(("roles", r))
            if e is None:
                err(f"unknown role: {r}")
            elif not e.disabled:
                live.append(r)
        if not live or len(live) < len(cell.roles):
            continue  # 모르는 역할은 위에서 냈고, 뺀 역할의 결과는 보지 않는다
        known = COMMON_RESULTS.union(*(role_results.get(r, set()) for r in live))
        for b in cell.branches:
            if b not in known:
                err(f"unknown result: {', '.join(live)} has no {b}")
    for role, name in flow.methods:
        if ("methods", f"{role}/{name}") not in found:
            err(f"unknown method: {role}/{name}")


def check(project: Path | None, base: Path = PLUGIN) -> list:
    found = resolve(project, base)
    live = {k: e for k, e in found.items() if not e.disabled}
    texts, unreadable = {}, []
    for k, e in live.items():
        try:
            texts[k] = _read(e.path)
        except BlockError as ex:
            unreadable.append((str(e.path), str(ex).split(": ", 1)[1]))
    live = {k: e for k, e in live.items() if k in texts}
    role_results = {}
    for (kind, name), text in texts.items():
        if kind == "roles":
            role_results.setdefault(name, set()).update(parse_role(text).get("results", []))
        elif kind == "methods":
            role_results.setdefault(name.split("/")[0], set()).update(parse_method(text)["adds-results"])
    errors = list(unreadable)
    for (kind, name), text in texts.items():
        err = lambda reason, p=live[(kind, name)].path: errors.append((str(p), reason))
        if kind == "roles":
            r = parse_role(text)
            for f in ROLE_FIELDS:
                if not r.get(f):
                    err(f"missing field: {f}")
            for v in r.get("results", []):
                if not RESULT_RE.match(v):
                    err(f"bad result value: {v}")
        elif kind == "methods":
            m = parse_method(text)
            if not m["when"]:
                err("missing when:")
            for v in m["adds-results"]:
                if not RESULT_RE.match(v):
                    err(f"bad result value: {v}")
        elif kind == "flows":
            _check_flow(text, found, role_results, err)
        elif kind == "runtimes" and not _header_when(text):
            err("missing when:")
        if kind != "templates":
            based = _header(text, "based-on")
            if based is not None and not BASED_ON_RE.match(based):
                err(f"bad based-on: {based}")
        if kind not in ("runtimes", "templates"):  # 기록 양식은 찾기만 하고 검사하지 않는다
            if live[(kind, name)].level == "project":
                text = _without_project_paths(text)
            for h in _harness_names(text):
                err(f"harness name outside runtimes: {h}")
    for p in sorted(Path(base).glob("guide*.md")) + [Path(base) / "authoring.md"]:
        if p.is_file():
            try:
                names = _harness_names(_read(p))
            except BlockError as ex:
                errors.append((str(p), str(ex).split(": ", 1)[1]))
                continue
            for h in names:
                errors.append((str(p), f"harness name outside runtimes: {h}"))
    _, bad, unreadable = _config_levels(project, base)
    errors += bad + unreadable
    errors.sort(key=lambda e: e[0])
    return [f"{p}: {r}" for p, r in errors]


def catalog(project: Path | None, base: Path = PLUGIN) -> list:
    out = []
    for (kind, name), e in _sorted_entries(resolve(project, base)):
        if e.disabled or kind not in ("roles", "methods"):
            continue
        text = _read(e.path)
        when = _keys(text).get("when", "") if kind == "roles" else parse_method(text)["when"]
        out.append((kind, name, e.level, when or "-"))
    return out


def _sorted_entries(found: dict) -> list:
    return sorted(found.items(), key=lambda kv: (KINDS.index(kv[0][0]), kv[0][1]))


def _original(project: Path, base: Path, kind: str, name: str, below: str):
    """below 아래 단계에서 처음 만나는 disabled 아닌 블록의 (단계, 경로). 없으면 None."""
    for level, d in levels(project, base):
        path = d / f"{kind}/{name}.md"
        if LEVELS.index(level) > LEVELS.index(below) and path.is_file() and not _disabled(path):
            return level, path
    return None


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def based_on(project: Path, base: Path, kind: str, name: str, level: str) -> str:
    found = None
    if kind in KINDS and kind != "templates" and (kind, name) in resolve(project, base):
        found = _original(project, base, kind, name, level)
    if found is None:
        raise BlockError(f"원본 블록이 없음: {kind} {name} ({level} 아래)")
    try:
        return f"based-on: {found[0]} {_hash(found[1])}"
    except OSError as e:
        raise BlockError(f"{found[1]}: unreadable: {e}")


def stale(project: Path, base: Path = PLUGIN) -> list:
    """원본과 어긋난 블록의 (종류, 이름, 단계, 상태, 원본 경로 또는 -). unknown은 list만 보인다."""
    dirs = dict(levels(project, base))
    out = []
    for (kind, name), e in _sorted_entries(resolve(project, base)):
        if e.disabled or kind == "templates":
            continue
        try:
            based = _header(_read(e.path), "based-on")
        except BlockError:
            continue  # check 오류로 나온다
        if based is None:
            found = _original(project, base, kind, name, e.level) if e.shadows else None
            if found:
                out.append((kind, name, e.level, "unknown", str(found[1])))
            continue
        if not BASED_ON_RE.match(based):
            continue  # check 오류로 나온다
        level, digest = based.split()
        # 적힌 단계의 원본과 견준다. 블록 자신의 단계나 그 위는 원본이 아니다
        path = None
        if level in dirs and LEVELS.index(level) > LEVELS.index(e.level):
            path = dirs[level] / f"{kind}/{name}.md"
        if path is None or not path.is_file() or _disabled(path):
            out.append((kind, name, e.level, "gone", "-"))
            continue
        try:
            current = _hash(path)
        except OSError:
            # check는 덮어쓰인 원본을 읽지 않으므로 여기서 알린다
            out.append((kind, name, e.level, "unknown", str(path)))
            continue
        if current != digest:
            out.append((kind, name, e.level, "changed", str(path)))
    return out


def _list_lines(project: Path, base: Path) -> list:
    out = []
    for (kind, name), e in _sorted_entries(resolve(project, base)):
        extra = "disabled" if e.disabled else (f"overrides {','.join(e.shadows)}" if e.shadows else "")
        out.append(f"{kind}\t{name}\t{e.level}\t{extra}")
    out += ["\t".join(("stale", *row)) for row in stale(project, base)]
    config = _config_levels(project, base)[0]
    for k, (v, level) in sorted(config.items()):
        out.append(f"config\t{k}\t{level}\t{json.dumps(v, ensure_ascii=False)}")
    if "api-cost-limit" not in config:
        out.append("config\tapi-cost-limit\t-\tnone")
    try:
        for seat, (level, cands) in models.seats(project).items():
            first = next((c for rung, c in cands if rung == "L1"), None)
            out.append(f"models\t{seat}\t{level}\t{first.model + ' ' + first.effort if first else 'none'}")
    except models.ModelError as e:
        out.append(f"! models: {e}")
    rows = audit.read()
    if rows:
        a, b, c, d = audit.stats(rows, project)
        out.append(f"audit\tproject {a}/{b}, all {c}/{d}")
    for (kind, name), e in _sorted_entries(resolve(project, base)):
        if kind == "roles" and not e.disabled:
            try:
                if not _keys(_read(e.path)).get("when"):
                    out.append(f"! {e.path}: no when:")
            except BlockError:
                pass  # check 오류로 나온다
    out += [f"! {e}" for e in check(project, base)]
    return out


USAGE = ("쓰는 법: check_blocks.py check [<프로젝트>] | paths|flows|catalog|config|list|recommends|stale <프로젝트>"
         " | based-on <프로젝트> <종류> <이름> [project|user]")


def main(argv: list) -> int:
    base = PLUGIN  # 호출 때 읽는다(테스트가 바꿀 수 있게)
    try:
        if argv[:1] == ["check"] and len(argv) <= 2:
            errs = check(Path(argv[1]) if len(argv) == 2 else None, base)
            print("\n".join(errs) if errs else "ok")
            return 1 if errs else 0
        if argv[:1] == ["based-on"] and len(argv) in (4, 5):
            level = argv[4] if len(argv) == 5 else "project"
            if level not in ("project", "user"):
                raise BlockError(USAGE)
            print(based_on(Path(argv[1]), base, argv[2], argv[3], level))
            return 0
        if len(argv) != 2 or argv[0] not in ("paths", "flows", "catalog", "config", "list", "recommends", "stale"):
            raise BlockError(USAGE)
        cmd, project = argv[0], Path(argv[1])
        if cmd == "paths":
            for (kind, name), e in _sorted_entries(resolve(project, base)):
                if not e.disabled:
                    print(f"{kind}\t{name}\t{e.level}\t{e.path}")
        elif cmd == "flows":
            for (kind, name), e in _sorted_entries(resolve(project, base)):
                if kind == "flows" and not e.disabled:
                    print(f"{name}\t{e.level}\t{parse_flow(_read(e.path)).when}")
        elif cmd == "stale":
            for row in stale(project, base):
                if row[3] != "unknown":
                    print("\t".join(row))
        elif cmd == "catalog":
            for row in catalog(project, base):
                print("\t".join(row))
        elif cmd == "config":
            print(json.dumps(merged_config(project, base), ensure_ascii=False, indent=2))
        elif cmd == "recommends":
            for (kind, name), e in _sorted_entries(resolve(project, base)):
                cond = _keys(_read(e.path)).get("recommend-at-start") if kind == "roles" and not e.disabled else None
                if cond:
                    print(f"{name}\t{e.path}\t{cond}")
        else:
            print("\n".join(_list_lines(project, base)))
        return 0
    except (BlockError, Hidden) as e:
        print(f"블록 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
