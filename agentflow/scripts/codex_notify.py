"""codex notify 스크립트: 턴이 끝날 때 마지막 답의 마지막 줄만 run에게 hc send로 보낸다.

모델이 아니라 codex 자신이 턴 끝에 이 스크립트를 부른다. 그래서 모델이 형식을 지키는 한 한 줄이 꼭 간다.
쓰는 법: codex -c 'notify=["python3","-I","<이 파일 절대 경로>","<run의 HC_TERMINAL_ID>"]' ...
codex는 JSON 한 덩어리를 마지막 인자로 붙인다.
"""
import json
import subprocess
import sys

MAX = 300  # 한 줄이 이보다 길면 잘라 보낸다(형식이 아니면 run이 다시 보내 달라고 한다)


def main() -> int:
    if len(sys.argv) < 3:
        return 0
    target, raw = sys.argv[1], sys.argv[-1]
    try:
        event = json.loads(raw)
    except ValueError:
        return 0
    if event.get("type") != "agent-turn-complete":
        return 0
    lines = [l.strip() for l in (event.get("last-assistant-message") or "").splitlines() if l.strip()]
    if not lines:
        return 0
    # codex는 대화 제목을 짓는 숨은 턴도 따로 돌리고, 그 끝에도 notify를 부른다. 답은 {"title": "..."} 한 줄이다.
    try:
        parsed = json.loads(lines[-1])
    except ValueError:
        parsed = None
    if isinstance(parsed, dict) and set(parsed) == {"title"}:
        return 0
    subprocess.run(["hc", "send", target, lines[-1][:MAX]], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    return 0


if __name__ == "__main__":
    sys.exit(main())
