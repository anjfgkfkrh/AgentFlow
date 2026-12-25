"""CLAUDE.md의 프로젝트 규칙과 codex용 AGENTS.md가 맞는지 본다.

codex는 AGENTS.md만 읽고 CLAUDE.md는 읽지 않는다(2026-12-03 확인). 메인은 codex나 agy 하위를 띄우기 전에
check로 보고, 다르면 하위에게 CLAUDE.md를 읽으라고 넘긴다(runtimes/codex.md, agy.md). 첫 줄의 해시는 0.27.0에서
없앤 agents-sync 스킬이 옮길 때 남긴 것이다. 옛 agentflow 단락은 해시에서 뺀다.

쓰는 법: python3 agents_sync.py <check|hash|strip> [프로젝트 루트]
  check: 같음 / 다름 / 없음(AGENTS.md 없음) / 수동(머리줄 없는 AGENTS.md) / 원본 없음 / 깨짐(단락 끝 표시 없음)
  hash:  CLAUDE.md 프로젝트 규칙 부분의 해시
  strip: CLAUDE.md 프로젝트 규칙 부분(agentflow 단락을 뺀 것)
"""
import hashlib
import re
import sys
from pathlib import Path

START = "<!-- agentflow:start -->"
END = "<!-- agentflow:end -->"
HEADER = re.compile(r"^<!-- agentflow:agents-sync claude-md=([0-9a-f]{12}) -->$")


class Broken(Exception):
    pass


def strip(text):
    """agentflow 단락을 빼고 줄 끝·앞뒤 빈 줄을 정리한 프로젝트 규칙 부분."""
    lines = [l.rstrip() for l in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    out, inside = [], False
    for line in lines:
        if line.strip() == START:
            if inside:
                raise Broken("agentflow 단락 시작이 두 번")
            inside = True
        elif line.strip() == END:
            if not inside:
                raise Broken("agentflow 단락 끝만 있음")
            inside = False
        elif not inside:
            out.append(line)
    if inside:
        raise Broken("agentflow 단락 끝 표시 없음")
    return "\n".join(out).strip("\n")


def digest(rules):
    return hashlib.sha256(rules.encode("utf-8")).hexdigest()[:12]


def header(h):
    return f"<!-- agentflow:agents-sync claude-md={h} -->"


def check(root):
    claude = root / "CLAUDE.md"
    if not claude.is_file():
        return "원본 없음"
    try:
        rules = strip(claude.read_text(encoding="utf-8"))
    except Broken:
        return "깨짐"
    if not rules:
        return "원본 없음"
    agents = root / "AGENTS.md"
    if not agents.is_file():
        return "없음"
    first = agents.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n", 1)[0].strip()
    m = HEADER.match(first)
    if not m:
        return "수동"
    return "같음" if m.group(1) == digest(rules) else "다름"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in ("check", "hash", "strip"):
        print(__doc__.strip().splitlines()[-4], file=sys.stderr)
        return 2
    root = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    if argv[0] == "check":
        print(check(root))
        return 0
    claude = root / "CLAUDE.md"
    if not claude.is_file():
        print("CLAUDE.md 없음", file=sys.stderr)
        return 1
    try:
        rules = strip(claude.read_text(encoding="utf-8"))
    except Broken as e:
        print(str(e), file=sys.stderr)
        return 1
    print(header(digest(rules)) if argv[0] == "hash" else rules)
    return 0


if __name__ == "__main__":
    sys.exit(main())
