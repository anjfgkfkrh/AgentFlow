# run: 후보 중 모델 고르기
> 읽는 때: run 3번(새 worker)·5번(리뷰)에서 맡길 모델을 정할 때. fix도 worker를 맡길 때 읽는다

`models.json`의 사다리 칸과 `review`에는 서로 바꿔 써도 되는 후보 모델이 여럿 있을 수 있다. 목표는 여러 구독의 사용량을 골고루 쓰는 것이다. 어느 후보를 고를지는 run이 판단한다(작업물이 아니라 맡길 모델의 판단이다). 정해진 계산은 `models.py`가 한다.

## 고르기
1. 후보를 본다: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/models.py candidates . <작업 폴더>/brief.md`(리뷰는 `<작업 폴더>/brief.md` 대신 `review`). `HC_TERMINAL_ID`가 없으면 끝에 `--claude`를 붙인다(Herdr로만 띄우는 `codex`·`agy:` 후보를 뺀다).
   - 한 줄이 후보 하나다: `<칸>\t<모델>\t<effort>\t<구독 칸>`. `<칸>`은 사다리 칸 이름(`L1`…), 브리프가 모델을 고정했으면 `-`, 리뷰면 `review`.
2. 결과에 따라:
   - 종료 코드 1(`모델 오류: …`): 멈추고 그 줄을 사람에게 보인다. `models.json`이나 브리프를 고치지 않는다.
   - 아무것도 없으면: 남은 후보가 Herdr 전용뿐이다. 멈추고 사람에게 묻는다(Herdr 안에서 다시 부르거나 `models.json`을 고친다).
   - 한 줄이면: 그 후보를 쓴다. 고르지 않았으니 `## 모델 고르기`에 적지 않는다.
   - 둘 이상이면: 3번으로.
3. 사용량을 본다. ai-usage 도구 `mcp__ai-usage__get_ai_usage`는 Claude Code에서 이름만 보이는 지연 도구다. 먼저 ToolSearch로 `select:mcp__ai-usage__get_ai_usage`를 불러온다(불러오지 않고 "도구가 없다"고 보지 않는다). 후보들의 구독 칸만 `provider`로 걸러 부른다: `claude` → `claude`, `codex` → `codex`, `antigravity-gemini`·`antigravity-3p` → `antigravity`(두 칸이 함께 온다). 결과가 크므로(약 5KB) 필요한 칸만 부른다.
4. 고른다. 재료는 구독 칸별 5시간·주간 사용 비율과 초기화 시각, `PLAN.md`의 남은 작업(`대기`·`진행`)과 그 칸, 앞선 `## 모델 고르기` 줄이다.
   - 후보들의 구독 칸 사용량이 골고루 되도록 고른다.
   - 어느 후보를 써도 비슷하다고 판단되면 목록의 앞 후보부터 쓴다.
   - 5시간 한도가 거의 찬 칸은 고르지 않는다. 후보의 칸이 모두 거의 찼으면 앞 후보를 쓴다(멈추지 않는다).
5. ToolSearch로도 도구가 없거나 도구가 오류를 내면 첫 후보를 쓴다. 멈추지 않는다(다른 설치에는 ai-usage가 없다). 이유에 "ai-usage 없음"이라고 적는다.

codex·agy 후보를 고르면 띄우기 전에 `codex.md`의 AGENTS.md 확인을 지금처럼 한다.

## 기록
- worker: 띄우기 전에 `PLAN.md` 그 작업의 `모델/effort` 칸을 고른 후보로 쓴다. 칸이면 `L1: codex / 기본`, 고정이면 `opus / high`. 되돌리기 새 worker는 이 칸의 모델을 그대로 쓰고 다시 고르지 않는다(한 시도 안에서 모델이 바뀌지 않게).
- 고른 경우만(후보 둘 이상) `PLAN.md` 끝 `## 모델 고르기` 절(없으면 만든다)에 한 줄을 더한다: `- <작업> 시도 <N> <worker|review>: <모델> — <한 줄 이유>`. 이유에는 근거가 된 사용 비율을 숫자로 적는다(예: `claude 주간 63%·codex 주간 21%, 비슷하지 않아 codex`).
- worker는 띄우기 전에 `PLAN.md`를 경로 지정으로 커밋한다(`git commit -m "agentflow: <작업> 시도 <N> 모델" -- work/<단계>/PLAN.md`). 첫 시도는 3번에 다른 커밋이 없으므로 이 커밋을 빠뜨리지 않는다. 리뷰 줄은 5번 결과의 `PLAN.md` 커밋에 같이 넣는다.
- 지시문 `tier=`는 칸 이름이 아니라 고른 후보의 `<모델>/<effort>`다(예: `tier=codex/기본`).
