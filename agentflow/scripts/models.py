"""models.json에서 자리별 모델 후보를 읽는다.

정해진 계산만 한다: 후보 목록과 구독 칸 대응. 판단(어느 후보를 고를지)은 하지 않는다. 그 판단은 메인이
guide-seats.md를 따라 한다.

쓰는 법:
  python3 models.py seat <프로젝트> <자리>
      사람이 정한 자리(think·build·check…)의 후보를 한 줄씩 `<칸>\t<모델>\t<effort>\t<구독 칸>`으로 찍는다.
      자리마다 프로젝트 → 사용자($AGENTFLOW_HOME, 기본 ~/.agentflow) → 플러그인 순서로, 그 자리를 가진
      첫 단계의 값을 통째로 쓴다. 후보가 없으면 아무것도 찍지 않는다(그 자리 일은 메인이 한다).
      `seats`가 없는 옛 모양 파일은 work.ladder를 build, review를 check, plan을 think로 읽는다.
  python3 models.py model-id <프로젝트> <모델>
      하네스에 넘길 실제 모델 이름 한 줄. codex는 seat와 같은 세 단계에서 처음 찾은 `codex.model`,
      `agy:<이름>`은 `<이름>`, 그 밖은 그대로다.
  오류면 stderr에 `모델 오류: …`를 쓰고 1로 끝난다.
"""
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

from user_home import Hidden, read_setting, user_home, visible

PLUGIN_MODELS = Path(__file__).resolve().parents[1] / "models.json"
RUNG = re.compile(r"^L[1-9][0-9]*$")
DEFAULT_EFFORT = "기본"
BASE_SEATS = ("think", "build", "check")
OLD_SEAT_KEYS = {"check": "review", "think": "plan"}  # 옛 형식 대응(build는 work.ladder)


class ModelError(Exception):
    pass


class Cand(NamedTuple):
    model: str
    effort: str


def pool(model: str) -> str:
    m = model.lower()
    if m in ("sonnet", "opus", "haiku"):
        return "claude"
    if m == "codex":
        return "codex"
    if m.startswith("agy:gemini-"):
        return "antigravity-gemini"
    if m.startswith("agy:"):
        return "antigravity-3p"
    return "claude"  # sonnet·opus·haiku 밖의 이름(fable, 전체 ID)도 Agent 도구로 띄우는 Claude 모델이다


def _cand(item) -> Cand:
    if not isinstance(item, dict) or not isinstance(item.get("model"), str) or not item["model"].strip():
        raise ModelError(f"후보에 model이 없다: {item!r}")
    effort = item.get("effort") or DEFAULT_EFFORT
    return Cand(item["model"].strip().lower(), str(effort).strip())


def _cands(items, where) -> list:
    if isinstance(items, dict):  # 예전 형식: 후보 하나
        items = [items]
    if not isinstance(items, list) or not items:
        raise ModelError(f"{where}에 후보가 없다")
    return [_cand(i) for i in items]


def _read_levels(root) -> list:
    files = [("project", Path(root) / ".agentflow" / "models.json"),
             ("user", visible(user_home() / "models.json")), ("base", PLUGIN_MODELS)]
    out = []
    for level, path in files:
        try:
            text = read_setting(path)
            if text is None:
                continue
            data = json.loads(text)
        except (OSError, ValueError) as e:
            raise ModelError(f"{level} 단계 {path.name}을 읽지 못했다: {e}")
        if not isinstance(data, dict):
            raise ModelError(f"{level} 단계 models.json이 객체가 아니다")
        out.append((level, data))
    return out


def _rungs(raw: dict, where) -> list:
    bad = [k for k in raw if not RUNG.match(k)]
    if bad:
        raise ModelError(f"칸 이름이 L1·L2… 형식이 아니다: {', '.join(bad)}")
    return [(k, c) for k in sorted(raw, key=lambda k: int(k[1:])) for c in _cands(raw[k], k)]


def _seat_in(data: dict, seat: str):
    """한 파일에서 자리의 [(칸, 후보)…]를 얻는다. 그 자리가 없으면 None, 있으면 빈 목록이어도 그 값이다."""
    if "seats" in data:
        table = data["seats"]
        if not isinstance(table, dict):
            raise ModelError("seats가 객체가 아니다")
        if seat not in table:
            return None
        if not isinstance(table[seat], dict):
            raise ModelError(f"seats.{seat}가 칸 객체가 아니다")
        return _rungs(table[seat], seat)
    if seat == "build":
        if "work" not in data:
            return None
        work = data["work"]
        if not isinstance(work, dict):
            raise ModelError("work가 객체가 아니다")
        if "ladder" not in work:
            return None
        ladder = work["ladder"]
        if isinstance(ladder, list):
            return [(f"L{i}", c) for i, item in enumerate(ladder, 1) for c in _cands(item, f"L{i}")]
        if isinstance(ladder, dict):
            return _rungs(ladder, "work.ladder")
        raise ModelError("work.ladder가 칸 객체가 아니다")
    key = OLD_SEAT_KEYS.get(seat)
    if key and key in data:
        return [("L1", c) for c in _cands(data[key], key)]
    return None


def _known_seats(levels: list) -> set:
    names = set(BASE_SEATS)
    for _, data in levels:
        if isinstance(data.get("seats"), dict):
            names |= set(data["seats"])
    return names


def _seat_from(levels: list, seat: str):
    for level, data in levels:
        found = _seat_in(data, seat)
        if found is not None:
            return level, found
    return None


def seat_cands(root, seat: str) -> tuple:
    levels = _read_levels(root)
    name = seat
    if seat not in _known_seats(levels):
        stem = re.sub(r"-[0-9]+$", "", seat)
        if stem in _known_seats(levels):
            name = stem
    return _seat_from(levels, name) or ("none", [])


def seats(root) -> dict:
    levels = _read_levels(root)
    names = list(BASE_SEATS) + sorted(_known_seats(levels) - set(BASE_SEATS) - {"main"})
    return {n: seat_cands(root, n) for n in names}


def _is_name(value) -> bool:
    """비지 않은 한 줄인가. 띄우는 명령에 그대로 들어가므로 줄바꿈을 받지 않는다."""
    return isinstance(value, str) and bool(value.strip()) and value.splitlines() == [value]


def model_id(root, model: str) -> str:
    if model.lower() == "codex":
        for level, data in _read_levels(root):
            if "codex" not in data:
                continue
            table = data["codex"]
            if not isinstance(table, dict):
                raise ModelError(f"{level} 단계 codex가 객체가 아니다")
            if "model" not in table:
                continue
            if not _is_name(table["model"]):
                raise ModelError(f"{level} 단계 codex.model이 모델 이름이 아니다: {table['model']!r}")
            return table["model"].strip()
        raise ModelError("codex.model이 어느 단계의 models.json에도 없다")
    name = model[len("agy:"):] if model.lower().startswith("agy:") else model
    if not _is_name(name):
        raise ModelError(f"모델 이름이 아니다: {model!r}")
    return name


def main(argv: list) -> int:
    try:
        if len(argv) == 3 and argv[0] == "seat":
            for rung, c in seat_cands(argv[1], argv[2])[1]:
                print(f"{rung}\t{c.model}\t{c.effort}\t{pool(c.model)}")
            return 0
        if len(argv) == 3 and argv[0] == "model-id":
            print(model_id(argv[1], argv[2]))
            return 0
        raise ModelError("쓰는 법: models.py seat <프로젝트> <자리> | model-id <프로젝트> <모델>")
    except (ModelError, Hidden) as e:
        print(f"모델 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
