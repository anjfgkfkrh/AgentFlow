---
name: agents-sync
description: CLAUDE.md의 프로젝트 규칙(agentflow 단락 제외)을 codex가 읽는 AGENTS.md로 옮길 때 사용한다. codex가 옮기고 줄마다 처리를 설명하면 상위(Opus)가 확인해 쓴다. run이 codex worker를 띄우기 전 해시가 다르면 사람에게 묻고 reviewer에게 맡긴다. 사람이 직접 불러도 된다.
argument-hint: (없음)
---

# agents-sync: CLAUDE.md → AGENTS.md

상위(Opus) 역할이다. codex(OpenAI Codex CLI)와 agy는 프로젝트 루트의 `AGENTS.md`를 스스로 읽고 `CLAUDE.md`는 읽지 않는다(2026-12-03 확인). 그래서 Claude worker만 아는 프로젝트 규칙을 codex worker도 알게 한다. 옮기는 일은 codex가 한다(자기 환경에 맞지 않는 줄을 가장 잘 안다). 확인과 쓰기는 이 스킬이 한다. 고치는 파일은 `AGENTS.md`와 기록 `.agentflow/agents-sync.md` 둘뿐이다.

플러그인 파일(`skills/work/codex.md`, `scripts/agents_sync.py`)은 Read 도구가 아니라 Bash `cat`·`cp`·`python3`으로 다룬다. 플러그인은 프로젝트 밖에 있어서 Read 도구는 권한을 묻고, Bash 읽기는 auto 모드에서 묻지 않는다.

- `<플러그인>`: 이 스킬 폴더의 두 단계 위 폴더(`${CLAUDE_PLUGIN_ROOT}`).
- `<임시 폴더>`: 세션의 임시 폴더(scratchpad. 없으면 `mktemp -d`). 프로젝트 안에 두지 않는다.
- `<codex 모델>`: `.agentflow/models.json`(없으면 `<플러그인>/models.json`)의 `codex.model`.

## 절차
0. 프로젝트 루트에서 `python3 <플러그인>/scripts/agents_sync.py check`를 돌린다.
   - `같음`: 할 일이 없다. 한 줄 `동기화: 같음 — AGENTS.md`로 끝낸다.
   - `원본 없음`: CLAUDE.md에 agentflow 단락 말고 규칙이 없다. `동기화: 같음 — 원본 없음`으로 끝낸다.
   - `깨짐`: agentflow 단락의 끝 표시가 없다. 고치지 않고 `동기화: 사람에게 — CLAUDE.md agentflow 단락 표시`로 끝낸다.
   - `수동`: 사람이 쓴 `AGENTS.md`다. 지시문에 `덮어쓰기: 예`가 없으면(사람이 직접 불렀으면 사람에게 물어 답이 예가 아니면) 고치지 않고 `동기화: 사람에게 — AGENTS.md 수동`으로 끝낸다.
   - `없음`·`다름`(또는 덮어쓰기로 정한 `수동`): 1번으로.
1. codex에게 옮기게 한다. 프로젝트 루트가 아니라 `<임시 폴더>/sync/`에서 돌린다(프로젝트에서 돌리면 옛 `AGENTS.md`를 지시로 읽어 섞는다).
   - `agents_sync.py strip` 결과를 `<임시 폴더>/sync/project-rules.md`로, `<플러그인>/skills/work/codex.md`를 `<임시 폴더>/sync/worker-env.md`로 둔다.
   - 아래 프롬프트를 `<임시 폴더>/sync-prompt.txt`로 저장하고 Bash 백그라운드로 돌려 끝나길 기다린다.
```
codex exec -C <임시 폴더>/sync --skip-git-repo-check -s read-only --ephemeral -m <codex 모델> -o <임시 폴더>/sync-draft.md "$(cat <임시 폴더>/sync-prompt.txt)" < /dev/null > /dev/null 2> <임시 폴더>/sync-err.txt
```
```
이 폴더의 project-rules.md는 Claude Code용 프로젝트 지시(CLAUDE.md에서 agentflow 단락을 뺀 것)다. worker-env.md는 이 프로젝트에서 네가(Codex CLI) worker로 일할 때 따르는 환경 지시다. 둘 다 읽고, project-rules.md를 Codex용 AGENTS.md로 옮겨라. 파일은 쓰지 말고 답으로만 낸다.
- 뜻을 바꾸지 않는다. 새 규칙이나 설명을 더하지 않는다. 원문 언어를 그대로 쓴다.
- Codex에서도 통하는 줄은 그대로 둔다.
- Claude Code에만 있는 것(스킬, 슬래시 명령, 서브에이전트, Claude 커넥터·MCP 도구 이름, 권한 모드)을 가리키는 줄은 Codex에 맞게 바꾸거나, 맞출 수 없으면 뺀다.
- worker가 아닌 다른 역할(plan·run·review·close 등)에게만 주는 지시는 뺀다.
- worker-env.md와 부딪치는 줄(예: 변경·커밋 전에 사람 확인, 커밋 금지, 다른 에이전트 시작)은 바꾸지도 빼지도 말고 그대로 두고 처리를 충돌로 적는다.
답은 아래 형식만 쓴다.
=== AGENTS.md ===
<본문>
=== 설명 ===
- <원본 줄 번호> | <그대로|바꿈|뺌|충돌> | <이유 한 줄>
project-rules.md의 빈 줄이 아닌 줄은 모두 번호 순으로 한 번씩 적는다.
```
2. 초안을 확인한다. `sync-draft.md`가 없거나 두 구분 줄이 없으면 한 번만 다시 돌리고, 또 실패하면 `동기화: 실패 — <sync-err.txt 요약>`으로 끝낸다. 확인은 이 순서다.
   - **빠짐:** `project-rules.md`의 빈 줄이 아닌 줄이 설명에 모두 있는가(번호로 대조). 빠진 줄은 원문 그대로 본문에 넣고 기록에 적는다.
   - **뜻:** `그대로`·`바꿈` 줄이 원문과 같은 뜻인가. 더해진 규칙·설명은 지운다.
   - **뺌:** 이유가 "Claude Code에만 있음" 또는 "다른 역할에게만"인가. 아니면 원문을 되살린다.
   - **충돌:** 모두 사람에게 묻는다. codex worker는 사람에게 묻지 않고(자동 검토) 직접 커밋하므로, 그대로 두면 worker가 멈추거나 질문을 남긴다. 직접 정하지 않는다. `worker-env.md`에 닿는데 `그대로`로 적힌 줄도 충돌로 본다.
3. 기록 `.agentflow/agents-sync.md`를 쓴다: 첫 줄 `agents_sync.py hash` 결과, 줄마다 `- <번호> <처리> — <원문 앞 40자> — <이유>[ — 확인: <고친 것>]`, 끝에 `## 사람에게` 절(충돌 줄과 질문, 없으면 `없음`).
4. 충돌이 있으면:
   - 사람이 직접 불렀으면 바로 묻고 답대로 본문을 정한다(유지·빼기·codex용 문장). 답을 기록의 그 줄 끝에 `— 사람: <답>`으로 적는다.
   - reviewer로 불렸으면 `AGENTS.md`를 쓰지 않고 기록만 커밋한 뒤 `동기화: 질문 — .agentflow/agents-sync.md`로 끝낸다. run이 사람 답을 SendMessage로 주면 위처럼 반영하고 5번으로.
5. `AGENTS.md`를 쓴다: 첫 줄은 `agents_sync.py hash` 결과(1번 이후 CLAUDE.md가 바뀌었으면 처음부터 다시), 둘째 줄 `<!-- CLAUDE.md에서 옮김. 직접 고치지 말고 CLAUDE.md를 고친 뒤 agents-sync. -->`, 그 뒤 확인한 본문. `agents_sync.py check`가 `같음`인지 본다.
6. `git add AGENTS.md .agentflow/agents-sync.md`만 커밋한다(`agents-sync: CLAUDE.md 규칙을 AGENTS.md로`). 한 줄 `동기화: 완료 — .agentflow/agents-sync.md`.

## 하지 않는 것
CLAUDE.md 고치기, 규칙을 새로 만들거나 넓히기, 충돌을 혼자 정하기, codex를 프로젝트 루트에서 돌리기, 사람이 쓴 AGENTS.md를 묻지 않고 덮어쓰기.
