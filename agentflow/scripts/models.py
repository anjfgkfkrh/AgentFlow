"""models.json의 사다리 칸·review 후보를 읽고 브리프 `모델:` 줄을 해석한다.

정해진 계산만 한다: 후보 목록, 구독 칸 대응, 다음 칸. 판단(어느 후보를 고를지)은 하지 않는다.
그 판단은 run 세션이 skills/run/pick.md를 따라 한다.

쓰는 법:
  python3 models.py candidates <프로젝트> <brief.md|review> [--claude]
      후보를 한 줄씩 `<칸>\t<모델>\t<effort>\t<구독 칸>`으로 찍는다. 칸은 사다리 칸 이름,
      브리프가 모델을 고정했으면 `-`, review면 `review`. --claude는 구독 칸이 claude인 후보만
      (Herdr 없이 서브에이전트로 띄울 수 있는 것). 남는 후보가 없으면 아무것도 찍지 않는다.
  python3 models.py next <프로젝트> <brief.md>
      브리프의 칸(고정이면 그 모델이 든 첫 칸)의 다음 칸 이름, 없으면 `없음`.
  models.json은 <프로젝트>/.agentflow/models.json, 없으면 플러그인의 models.json.
  오류면 stderr에 `모델 오류: …`를 쓰고 1로 끝난다.
"""
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

PLUGIN_MODELS = Path(__file__).resolve().parents[1] / "models.json"
RUNG = re.compile(r"^L[1-9][0-9]*$")
DEFAULT_EFFORT = "기본"


class ModelError(Exception):
    pass


class Cand(NamedTuple):
    model: str
    effort: str


class Config(NamedTuple):
    review: list
    ladder: dict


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


def load(root: Path) -> Config:
    path = Path(root) / ".agentflow" / "models.json"
    if not path.is_file():
        path = PLUGIN_MODELS
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ModelError(f"{path.name}을 읽지 못했다: {e}")
    if not isinstance(data, dict):
        raise ModelError("models.json이 객체가 아니다")
    review = _cands(data.get("review"), "review")
    ladder_raw = (data.get("work") or {}).get("ladder")
    if isinstance(ladder_raw, list):  # 예전 형식: 배열 한 칸에 후보 하나, default는 무시
        ladder = {f"L{i}": _cands(c, f"L{i}") for i, c in enumerate(ladder_raw, 1)}
    elif isinstance(ladder_raw, dict):
        bad = [k for k in ladder_raw if not RUNG.match(k)]
        if bad:
            raise ModelError(f"칸 이름이 L1·L2… 형식이 아니다: {', '.join(bad)}")
        keys = sorted(ladder_raw, key=lambda k: int(k[1:]))
        ladder = {k: _cands(ladder_raw[k], k) for k in keys}
    else:
        ladder = {}
    if not ladder:
        raise ModelError("work.ladder에 칸이 없다")
    return Config(review, ladder)


def parse_model_line(brief_text: str) -> tuple:
    for line in brief_text.splitlines():
        if line.startswith("모델:"):
            value = line[len("모델:"):].split("|")[0].strip()
            break
    else:
        raise ModelError("브리프에 `모델:` 줄이 없다")
    if RUNG.match(value.upper()):
        return (value.upper(), None, None)
    model, _, rest = value.partition("/")
    if RUNG.match(model.strip().upper()):
        raise ModelError(f"칸 이름 뒤에는 effort를 쓰지 않는다(effort는 칸의 후보가 가진다): {value}")
    model = model.strip().lower()
    if not model:
        raise ModelError(f"`모델:` 줄을 읽지 못했다: {value}")
    rest = rest.strip()
    if rest.startswith("effort:"):
        rest = rest[len("effort:"):].strip()
    return ("-", model, rest or DEFAULT_EFFORT)


def _read_brief(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as e:
        raise ModelError(f"브리프를 읽지 못했다: {e}")


def _rung_of(cfg: Config, rung, model, effort):
    if rung != "-":
        if rung not in cfg.ladder:
            raise ModelError(f"models.json에 없는 칸 {rung}")
        return rung
    for name, cands in cfg.ladder.items():
        if Cand(model, effort) in cands:
            return name
    return None


def candidates(root, target, claude_only=False) -> list:
    cfg = load(root)
    if target == "review":
        rows = [("review", c) for c in cfg.review]
    else:
        rung, model, effort = parse_model_line(_read_brief(target))
        if rung == "-":
            rows = [("-", Cand(model, effort))]
        else:
            _rung_of(cfg, rung, None, None)
            rows = [(rung, c) for c in cfg.ladder[rung]]
    out = [(r, c, pool(c.model)) for r, c in rows]
    if claude_only:
        out = [x for x in out if x[2] == "claude"]
    return out


def next_rung(root, brief) -> str:
    cfg = load(root)
    rung, model, effort = parse_model_line(_read_brief(brief))
    cur = _rung_of(cfg, rung, model, effort)
    names = list(cfg.ladder)
    if cur is None or names.index(cur) + 1 >= len(names):
        return "없음"
    return names[names.index(cur) + 1]


def main(argv: list) -> int:
    try:
        if len(argv) >= 3 and argv[0] == "candidates" and argv[3:] in ([], ["--claude"]):
            for rung, c, p in candidates(argv[1], argv[2], argv[3:] == ["--claude"]):
                print(f"{rung}\t{c.model}\t{c.effort}\t{p}")
            return 0
        if len(argv) == 3 and argv[0] == "next":
            print(next_rung(argv[1], argv[2]))
            return 0
        raise ModelError("쓰는 법: models.py candidates <프로젝트> <brief.md|review> [--claude] | next <프로젝트> <brief.md>")
    except ModelError as e:
        print(f"모델 오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
