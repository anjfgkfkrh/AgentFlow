# codex worker 맡기기
> 읽는 때: run이 맡길 worker 모델이 `codex`일 때(브리프 고정 또는 `pick.md`로 고른 후보)

worker를 Claude 대신 OpenAI Codex CLI로 돌린다. 그 밖의 절차(시도 번호, 파일 옮기기, 질문·되돌리기, 끝내기)는 `SKILL.md` 그대로다.

## 조건
- Herdr로만 띄운다. `HC_TERMINAL_ID`가 없으면 맡기지 않고 멈춰 사람에게 묻는다. Sonnet으로 몰래 바꾸지 않는다.
- 처음 쓰는 폴더는 codex 신뢰 창이 뜰 수 있다. 사람이 넘긴다. 기본 codex(`~/.codex`)에서 이미 신뢰한 프로젝트는 권한 변환이 codex 홈에 옮겨 적어 뜨지 않는다.
- 권한은 `herdr.md` "권한"이 만든 codex 홈(`CODEX_HOME`, `.agentflow/permissions/codex/worker/`)의 권한 프로필이다(2026-12-05 실험).
  - 셸 명령은 샌드박스 안에서 돈다. 작업 폴더와 `.git`은 쓰고, `.agentflow/permissions/`와 그 밖은 읽기만 한다. 권한 파일의 읽기 deny(`.env` 등)는 codex에는 넣지 않는다. 파일 deny가 하나라도 있으면 allow 명령도 샌드박스 안에서 돌기 때문이다(2026-12-11 실측). 그래서 codex worker는 `.env`를 읽을 수 있다. 사람 홈 아래 node(nvm 등)는 설치 폴더를 읽기로 연다. 네트워크는 권한 파일 `network.allow`와 브리프 `## 필요한 접속`에 적은 호스트만 열린다(없으면 네트워크 없음). 직접 TCP도 그 목록을 따르지만, 샌드박스 안의 `localhost`는 사람 컴퓨터가 아니어서 로컬 서비스(DB 등)에 `localhost`로 직접 붙지 못한다(프록시를 따르는 `curl` 등은 `localhost`를 allow하면 닿는다). 그런 서비스는 클라이언트 명령 allow(샌드박스 밖에서 돈다)나 사람 컴퓨터의 LAN IP 접속 allow로 연다.
  - allow 명령은 묻지 않고 샌드박스 밖에서 돌고(사람 셸과 같은 PATH·네트워크·`/tmp`·로컬 포트). 그 명령만 단독으로 불렀을 때다. `export …` 줄이나 `&& git status`를 붙인 스크립트는 샌드박스 안에서 돈다(2026-12-11 실측). PATH가 사람 셸과 같은 것은 띄우는 명령이 run 세션의 PATH를 `env PATH="$PATH"`로 넘기기 때문이다. Herdr 서버는 대화형 셸 설정(`~/.bashrc`의 nvm 등)을 읽지 않은 환경이라, 넘기지 않으면 codex가 nvm의 `pnpm`·`node`를 찾지 못한다(2026-12-11 실측). 샌드박스 안은 `/tmp`를 쓸 수 있지만 로컬 포트를 열지 못하므로 서버를 띄우는 검사(e2e 등)는 브리프 `## 필요한 명령`에 넣어야 한다. deny 명령은 막힌다. 그 밖에 샌드박스를 벗어나려는 명령은 codex 자동 검토(`approvals_reviewer = "auto_review"`)가 판단한다.
  - 로그인은 홈의 `auth.json` 링크로 기본 codex 것을 쓴다(샌드박스 안에서는 보이지 않는다). 세션 기록은 그 홈 `sessions/`에 쌓인다.
  - `-s`·`-a`·`--approve-for-me`는 넘기지 않는다(권한 프로필을 덮는다).
- 커밋은 codex worker가 Claude worker처럼 직접 한다. 결과 한 줄은 codex가 결과 파일에 쓴다(`herdr.md`).

## AGENTS.md 확인 (이 run 세션에서 codex worker를 처음 띄우기 전에 한 번)
codex는 `CLAUDE.md`를 읽지 않고 `AGENTS.md`만 읽는다. 프로젝트 루트에서 `python3 <플러그인>/scripts/agents_sync.py check`를 돌린다.
- `같음`·`원본 없음`: 그대로 띄운다.
- `없음`·`다름`: 멈추고 묻는다. "CLAUDE.md의 프로젝트 규칙이 AGENTS.md에 <없습니다|반영돼 있지 않습니다>. codex는 CLAUDE.md를 읽지 않습니다. agents-sync로 동기화할까요?"
- `수동`: 사람이 쓴 AGENTS.md다. 멈추고 "agents-sync로 덮어쓸까요, 그대로 둘까요?"를 묻는다. 답이 없거나 애매하면 그대로 둔다.
- `깨짐`: 멈추고 "CLAUDE.md의 agentflow 단락 끝 표시가 없습니다"라고 알린다. 사람이 고친 뒤 다시 본다.
- 동기화하기로 하면 `agentflow:reviewer`에게 `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/models.py candidates <프로젝트> review --claude`의 첫 줄 모델·effort로 맡긴다(없으면 멈추고 묻는다). 지시문은 1줄 `agentflow: role=sync task=work/<단계>/agents-sync attempt=0 tier=<모델>/<effort|기본>`(그 폴더는 만들지 않는다), 2줄 `작업 폴더: .agentflow`, 3줄 `스킬: agentflow:agents-sync`, 덮어쓰기면 4줄 `덮어쓰기: 예`. 한 줄은 앞머리만 읽는다.
  - `동기화: 완료|같음 — …`: 띄운다.
  - `동기화: 질문 — <기록 경로>`: 사람에게 "<기록 경로>의 `## 사람에게` 절을 보고 답해 주세요"라고 묻고, 답을 그대로 같은 reviewer에게 SendMessage로 보낸 뒤 다시 한 줄을 받는다.
  - `동기화: 사람에게|실패 — …`: 멈추고 그 줄을 사람에게 보인다.
- 사람이 동기화하지 않기로 하면 이 세션에서는 다시 묻지 않고 띄운다.

## 띄우기
- `<플러그인>`: 이 스킬 폴더(`skills/run/`)의 두 단계 위 폴더의 절대 경로. codex는 변수를 풀지 못하므로 실제 경로를 글자로 넣는다.
- `<codex 모델>`: `.agentflow/models.json`(없으면 `<플러그인>/models.json`)의 `codex.model`.
- effort는 고른 후보의 effort다(run은 `PLAN.md` 그 작업 `모델/effort` 칸, fix는 `pick.md`로 고른 값). `기본`이면 `-c 'model_reasoning_effort=…'`를 뺀다. 확인된 값은 `low`·`medium`·`high`.
- `<이름>`: `herdr.md` "띄우기"의 하위 이름(`<단계>-<작업>` 소문자).
```
python3 <플러그인>/scripts/sessions.py mark codex --home <codex 홈>
rm -f <작업 폴더>/result
hc run --bg --name <이름> --cwd <프로젝트> env PATH="$PATH" CODEX_HOME=<codex 홈> codex --strict-config -m <codex 모델> -c 'model_reasoning_effort="<effort>"' "<표시 줄>
작업 폴더: <경로>
[되돌리기: <review.md 경로>]
결과 파일: <작업 폴더>/result
먼저 <플러그인>/skills/work/codex.md 를 읽고 그대로 따라라."
hc wait --children any
```
- `<codex 홈>`: `herdr.md` "권한"을 `worker codex`로 돌려 찍힌 폴더.
- 세션 기록(`mark` 뒤 첫 결과를 받고 `record`)은 `herdr.md` "세션 기록"대로 한다.
- 표시 줄은 `SKILL.md` 형식 그대로이고 `tier=codex/<effort|기본>`이다.
- 띄운 뒤 `hc get <이름> --json`의 `argv`에 `<플러그인>` 자리가 실제 경로로 들어갔는지 한 번 본다.

## 한 줄 받기
`herdr.md`의 "결과 받기"대로 받는다. 끝내기도 `herdr.md`대로다.
