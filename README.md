# AgentFlow

AgentFlow는 Claude Code 플러그인 **agentflow**를 담은 저장소다. agentflow는 개발을 **역할별로 나눈 짧은 세션**으로 진행하게 하는 업무 매뉴얼(스킬 묶음)이다.

- **목적:** 긴 세션 하나로 개발하면 대화가 쌓일수록 요청마다 보내는 토큰이 커진다. 일을 작은 세션으로 나눠 토큰을 줄인다.
- **대가와 해결:** 세션을 나누면 앞에서 정한 것을 잊기 쉽다. 그래서 상태와 결정을 **파일에 적고**, 다음 세션은 그 파일만 읽고 시작한다.
- **역할 나누기:** 설계 판단과 리뷰는 Opus, 구현은 Sonnet(필요하면 Opus까지 올림. 선택하면 OpenAI Codex), 방향과 큰 결정은 사람이 한다.
- **강제 장치는 없다.** 작업 범위와 규칙은 권한이나 hook으로 막지 않는다. 지시를 따르게 하고, 어긴 것은 리뷰가 찾는다. Herdr로 띄우는 하위에 거는 권한 파일(아래)도 위험한 명령·비밀 파일을 막는 실수 방지 장치이고 보안 경계가 아니다.

## 한눈에 보는 흐름

```mermaid
flowchart TD
    Q0["0. 요구사항 문서<br/>(사람이 plan 전에 정리)"] --> P["1. 계획: /agentflow:plan 단계 요구사항문서<br/>(사람 + Opus)<br/>PLAN.md, 작업별 brief.md"]
    P --> A{사람이 작업 목록 승인}
    A -->|승인| R["2. 진행: /agentflow:run 단계<br/>(Sonnet, 새 세션)<br/>작업을 하나씩 맡김"]
    R --> W["worker가 작업 하나 구현<br/>(Sonnet, 선택: Codex)<br/>커밋, handoff.md"]
    W -->|완료| V["reviewer가 리뷰<br/>(Opus, 선택: agy 모델)"]
    V -->|통과| N{남은 작업?}
    N -->|있음| W
    V -->|반려| D["reviewer가 진단<br/>브리프 보완 또는 모델 올림"]
    W -->|보고함| D
    D -->|다시 시도| W
    D -->|사람에게| H["run이 멈추고 사람에게 알림"]
    N -->|없음| S{사람이 결과 승인}
    S -->|승인| C["3. 닫기: /agentflow:close 단계<br/>문서 점검, 교훈 정리<br/>보관소로 옮기고 기본 브랜치에 합침"]
```

질문, 되돌리기, 계획 비평, 단계 전체 리뷰, 문제 고치기(fix) 같은 갈래는 아래 각 절에 있다.

사람이 직접 입력하는 것은 세 명령뿐이다: `/agentflow:plan <단계> <요구사항 문서>`, `/agentflow:run <단계>`, `/agentflow:close <단계>`. 필요할 때 `/agentflow:fix <단계>`(단계 리뷰 항목)와 `/agentflow:fix --issues <번호들>`(알려진 문제)을 더 쓴다. 나머지는 run이 하위 에이전트에게 맡긴다.

**요구사항 정의는 agentflow에 들어 있지 않다.** 무엇을 만들지는 사람이 plan 전에 문서로 정리해 둔다(예: superpowers의 brainstorming으로 설계 문서를 쓴다). 이 단계를 스킬로 둘지는 아직 정하지 않았다.

## 역할

| 역할 | 기본 모델 | 하는 일 | 하지 않는 일 |
|---|---|---|---|
| 사람 | — | 목표 정하기, 작업 목록·큰 결정 승인, 단계 결과 승인 | — |
| **plan** | Opus | 요구사항 문서를 읽고 `PLAN.md`(작업 목록)와 작업별 `brief.md`(지시서)를 쓴다. 승인 뒤 브랜치 `af/<단계>`를 만든다 | 요구사항 정하기, 구현 |
| **run** | Sonnet | 작업을 순서대로 worker·reviewer에게 맡기고, 결과 한 줄을 읽어 `PLAN.md` 상태를 고친다 | 코드 읽기, 판단, 권한 대신 승인 |
| **worker** | Sonnet medium (선택: Codex) | 브리프 하나를 구현·검사·커밋하고 `handoff.md`(인계)를 쓴다 | 영구 문서(`docs/`) 수정, 설계 판단 |
| **reviewer (review)** | Opus | 빈 컨텍스트로 diff와 인계를 대조하고 검사를 다시 돌려 통과·반려를 정한다. 통과면 다음 브리프를 맞추고, 문서 점검이 쓸 결정을 `review.md`에 남긴다 | 영구 문서(`docs/`) 고치기, 작업 대화 읽기, 큰 결정 혼자 정하기 |
| **reviewer (diagnose)** | Opus | 반려·보고된 작업의 원인을 분류하고 다시 시도할 방법을 정한다 | 같은 원인 판정만 되풀이하기 |
| **reviewer (lessons)** | Opus | 닫는 단계의 기록을 `docs/LESSONS.md`와 대조하고 다른 단계에도 통하는 교훈을 더한다(close가 맡김) | 한 작업에만 통하는 사실 남기기 |
| **reviewer (docs-check)** | Opus | 닫는 단계의 변경·인계·리뷰 결정을 `docs/`의 SPEC·DECISIONS·STATE에 한 번에 반영한다(close가 맡김) | 의도인지 기록이 없는 차이를 혼자 정하기 |
| **close** | Sonnet | 문서 점검·교훈 정리를 맡긴 뒤 승인된 단계를 보관소로 옮긴다. 단계 브랜치를 기본 브랜치에 합치고 원격이 있으면 push한다 | 확인 전 삭제, 교훈·문서 직접 판단, `--force` push, 충돌 풀기 |
| **fix** | Opus | 단계 리뷰 항목·알려진 문제를 사실 확인하고 영향이 큰 것만 재현 테스트로 고친다. 나머지는 `docs/KNOWN_ISSUES.md`에 남긴다 | 작은 문제 고치기, 재현 테스트 없이 고쳤다고 하기 |

모델은 프로젝트의 `.agentflow/models.json` 한 파일에서 바꾼다(첫 plan이 기본값을 복사해 둔다). 세션 모델이 설정과 다르면 plan·run·close·fix가 시작할 때 경고하고 묻는다.

### 모델 사다리와 후보 고르기

worker 모델은 사다리 칸(`L1`·`L2`…)으로 정하고, 칸과 작업 리뷰(`review`)에는 서로 바꿔 써도 되는 후보를 여럿 둘 수 있다. 기본값은 칸마다 후보 하나라 예전과 똑같이 돈다.
```json
"review": [{"model": "opus", "effort": "기본"}],
"work": {
  "ladder": {
    "L1": [{"model": "sonnet", "effort": "medium"}],
    "L2": [{"model": "sonnet", "effort": "high"}],
    "L3": [{"model": "opus",   "effort": "medium"}]
  }
}
```
- 브리프는 보통 칸 이름을 적는다(`모델: L1`). 사람이 요청했거나 교훈이 특정 모델을 가리킬 때만 plan이 모델을 고정한다(`모델: Opus / effort: high`). 능력 부족이면 diagnose가 다음 칸으로 올린다.
- 칸이나 `review`에 후보가 둘 이상이면 run이 맡길 때마다 ai-usage MCP(`get_ai_usage`)로 후보들의 구독(Claude·Codex·Antigravity) 사용량을 보고, 구독 사용량이 골고루 되도록 고른다. 어느 후보든 비슷하면 목록의 앞 후보를 쓰고, 5시간 한도가 거의 찬 구독은 고르지 않는다. ai-usage가 없으면 첫 후보를 쓴다. 고른 모델과 이유(사용 비율)는 `PLAN.md` `## 모델 고르기`에 남고, 되돌리기는 같은 시도의 모델을 그대로 쓴다.
- Herdr 밖에서는 Herdr로만 띄우는 후보(`codex`, `agy:`)를 빼고 고른다. 남는 후보가 없으면 run이 멈추고 묻는다.
- 칸·후보 계산은 `scripts/models.py`가 한다. 예전 형식(`work.default`와 배열 사다리) 파일도 칸 `L1`…로 읽는다.

### 선택: worker를 Codex로

Claude 5시간 한도를 아끼려고 worker만 OpenAI Codex CLI(ChatGPT 구독)로 돌릴 수 있다. 나머지 역할은 그대로 Claude다.

- **준비:** Codex CLI 설치와 로그인(`codex login`), Herdr(`hc`). codex worker는 Herdr로만 띄운다.
- **켜기:** 프로젝트 `.agentflow/models.json`의 사다리 칸에 codex 후보를 더한다. 실제 모델은 `codex.model`(기본 `gpt-6.2-sol`)이다. 아래처럼 두면 브리프 `모델: L1`인 작업을 run이 사용량을 보고 Sonnet과 Codex에 나눠 맡긴다(위 "모델 사다리와 후보 고르기"). Codex만 쓰려면 `L1`에 codex 후보 하나만 둔다.
  ```json
  "work": {
    "ladder": {
      "L1": [{"model": "sonnet", "effort": "medium"}, {"model": "codex", "effort": "medium"}],
      "L2": [{"model": "sonnet", "effort": "high"}, {"model": "codex", "effort": "high"}],
      "L3": [{"model": "opus", "effort": "medium"}]
    }
  }
  ```
- **다른 점:** codex는 권한 파일(아래 "권한 파일")로 만든 codex 홈(`.agentflow/permissions/codex/worker/`)의 샌드박스 안에서 돈다. 작업 폴더와 `.git`만 쓰고, 네트워크는 권한 파일·브리프에 적은 호스트만 열린다(없으면 없음). 샌드박스를 벗어나려는 명령은 codex 자동 검토가 판단한다. 로그인은 기본 codex(`~/.codex/auth.json`) 링크를 쓴다. 커밋은 Claude worker처럼 codex가 체크포인트마다 직접 하고, 결과 한 줄은 codex가 작업 폴더의 `result` 파일에 쓰고 run이 읽는다. 처음 쓰는 폴더는 codex 신뢰 창이 뜬다. 사람이 넘긴다.
- **사용량:** codex 사용량은 codex 화면 아래 줄(`5h …% left`)에서 본다.

### 권한 파일 (Herdr 하위)

Herdr로 띄우는 하위(worker, reviewer)의 권한을 프로젝트 파일로 관리한다. 설정하지 않아도 기본값으로 돈다. 보안 경계가 아니라 실수를 줄이는 장치다.

- **파일:** 첫 plan이 `.agentflow/permissions/`에 `common.json`(모든 역할)·`worker.json`·`reviewer.json`(review·diagnose)을 플러그인 템플릿에서 복사한다. 그 뒤로는 이 파일들만 쓰므로 프로젝트 권한은 여기서 고친다.
  ```json
  { "commands": { "allow": ["docker compose"], "deny": ["git push", "sudo", "rm -rf"] },
    "read": { "deny": [".env", "secrets/"] }, "write": { "deny": ["infra/"] },
    "network": { "allow": ["api.upbit.com", "**.supabase.co"], "deny": [] } }
  ```
  - 명령은 앞 단어로 적는다(`*`·셸 기호 없이). 경로는 프로젝트 루트 기준의 정확한 파일이나 폴더(`/`로 끝)다. agy가 글롭을 받지 않아서다.
  - 접속(`network`)은 호스트만 적는다(`https://`·경로·포트 없이, `*.`은 하위 도메인만, `**.`은 그 호스트와 하위 도메인). codex는 적힌 호스트만 열리고 직접 TCP도 그 목록을 따른다(없으면 네트워크 없음). agy는 `read_url(호스트)`로 바꾸며 그 호스트의 하위 도메인까지 열린다. Claude Code는 원래 네트워크가 열려 있고, 접속 allow·deny 모두 적용되지 않는다(deny도 막지 못한다). codex 샌드박스 안의 `localhost`는 사람 컴퓨터가 아니어서 로컬 DB 등에 직접 붙지 못한다. ssh와 로컬 DB는 접속 칸이 아니라 명령 allow로 연다(`ssh devbox`, `npm test` 등). 그 명령은 codex 샌드박스 밖에서 돌고, 앞 단어가 정확히 같아야 맞는다(옵션을 끼우면 안 맞는다).
  - 판정: allow는 묻지 않고 실행, deny는 거부, 그 밖은 auto(codex는 자동 검토)가 판단한다. 읽기·쓰기는 원래 허용되고 deny만 적는다.
- **작업별:** 브리프 `## 필요한 명령`·`## 필요한 접속`(plan이 씀)은 그 작업의 worker·reviewer에 allow로 더한다. deny는 풀지 못한다.
- **합치기:** 역할 파일이 common deny와 같은 항목을 allow하면 그 역할에서는 빠진다. 브리프가 deny를 풀려 하거나 넓은 deny 안에 좁은 allow가 있으면 run이 멈추고 묻는다.
- run이 띄울 때마다 `scripts/permissions.py build`가 하네스별 설정(`out/`의 Claude·agy `--settings` 파일, `codex/<역할>/` codex 홈)을 만든다. `.agentflow/permissions/`는 하위가 쓰지 못한다.
- 알려진 빈틈: allow한 인터프리터(`python3` 등)로 읽기 deny를 피할 수 있다. 서브에이전트 모드(기본)에는 적용되지 않는다(run 세션의 권한을 쓴다).
- **프로젝트 규칙(AGENTS.md):** codex는 `CLAUDE.md`를 읽지 않고 `AGENTS.md`만 읽는다. run은 codex worker를 처음 띄우기 전에 `scripts/agents_sync.py check`로 CLAUDE.md의 프로젝트 규칙(agentflow 단락 제외)과 AGENTS.md 첫 줄의 해시를 비교하고, 다르거나 없으면 멈춰 `agentflow:agents-sync`로 동기화할지 묻는다. 동기화는 codex가 옮기고 줄마다 처리(그대로·바꿈·뺌·충돌)를 설명하면 Opus가 확인해 쓴다. 충돌(예: 사람 확인을 요구하는 규칙)은 사람에게 묻는다. 사람이 쓴 AGENTS.md(해시 줄 없음)는 묻지 않고 덮어쓰지 않는다. 직접 부를 수도 있다: `/agentflow:agents-sync`.

### 선택: 작업 리뷰를 agy 모델로 (실험)

작업 리뷰(`agentflow:review`)만 Antigravity CLI(`agy`)의 모델로 돌릴 수 있다. 진단과 close의 reviewer는 그대로 Claude다.

- **준비:** agy 설치와 로그인, Herdr(`hc`). agy reviewer는 Herdr로만 띄운다.
- **켜기:** 프로젝트 `.agentflow/models.json`의 `review` 후보에 `agy:<모델>`을 더한다(목록은 `agy models`). effort는 모델 이름에 들어 있다. 아래처럼 두면 run이 사용량을 보고 Claude Opus와 agy에 리뷰를 나눠 맡기고, agy만 쓰려면 agy 후보 하나만 둔다.
  ```json
  "review": [{"model": "opus", "effort": "기본"}, {"model": "agy:claude-opus-5-5-medium"}]
  ```
- **다른 점:**
  - 플러그인을 agy에 설치하지 않는다. run이 첫 프롬프트로 `skills/review/agy.md`를 읽게 한다.
  - 권한은 `--mode auto`에 권한 파일(reviewer)로 만든 이 세션 전용 규칙을 더한다. agy 셸은 샌드박스라서 git 쓰기는 샌드박스 밖 실행을 요청하고, 그 판단은 agy auto 모드가 한다.
  - Herdr가 agy의 일하는 상태를 보지 못하므로 run은 결과 파일이 생길 때까지 기다린다.
  - agy는 `AGENTS.md`를 읽으므로 codex처럼 AGENTS.md 확인을 거친다.
- **사용량:** `agy usage`로 본다.
- 확인 결과: agy Opus medium으로 질문, 되돌리기, 반려, 통과 뒤 다음 브리프 고치기를 확인했다(2026-12-05). Gemini 모델은 아직 확인하지 않았다.

### 선택: plan 비평을 다른 모델로

plan(Opus)이 계획과 브리프를 다 쓴 뒤, 사람에게 보이기 전에 다른 모델(예: Gemini Neon)이 읽기만 하고 빠진 요구사항·작업 사이 충돌·검증할 수 없는 완료 조건·모호한 점을 목록으로 낸다. 판정과 반영은 plan이 하고, 사람은 모든 항목과 그 처리(반영·기각·사람에게)를 함께 본다.

- **준비:** Antigravity CLI(`agy`) 설치와 로그인(Google AI Pro 구독은 Antigravity 안에서만 쓰인다). 모델 이름은 `agy models`. Claude 모델도 고를 수 있지만 agy의 Claude 한도를 많이 쓴다(Opus 리뷰 한 번에 주간 약 12%p).
- **켜기:** 프로젝트 `.agentflow/models.json`에 한 줄을 더한다. 키가 없으면 꺼진다(기본).
  ```json
  "critique": {"model": "gemini-4-neon-medium"}
  ```
- **다른 점:** agy를 셸 명령과 파일 쓰기를 막는 설정으로 돌려 파일을 고치지 않는다. 결과는 `work/<단계>/plan-critique.md`이고 계획과 함께 커밋된다. 한 계획에 한 번만 부르고, 실패하면 비평 없이 올린다고 알린다. 절차는 `skills/plan/critique.md`.
- **사용량:** `agy usage`.

### 선택: 단계 전체 리뷰를 다른 모델로

작업별 리뷰는 자기 작업의 diff만 봐서 작업 사이의 문제와 요구사항 대비 빠진 것을 놓친다. 모든 작업이 통과하면 run이 단계 전체 diff(`work/` 제외)를 만들어 다른 모델에게 읽기만 시킨다. 비평가는 작업 사이 문제·요구사항 빠짐·버그를 적고, 모호한 점은 "사람에게 묻기"에 질문으로 남긴다. 판정·수정은 하지 않고 run도 내용을 읽지 않는다. 항목마다 영향(사용자가 무엇을 못 하게 되나)과 일어나는 조건을 함께 적지만 심각도는 매기지 않는다. 결과는 `work/<단계>/stage-review.md`다. 확인하고 고치려면 `/agentflow:fix <단계>`(아래 "문제 고치기" 절), 그대로 닫으려면 사람이 결과를 승인할 때 참고만 한다.

- **준비·사용량:** 위 plan 비평과 같다(`agy`, `agy usage`).
- **켜기:** 프로젝트 `.agentflow/models.json`에 한 줄을 더한다. 키가 없으면 꺼진다(기본).
  ```json
  "stage-review": {"model": "gemini-4-neon-medium"}
  ```
- 절차는 `skills/run/stage-review.md`.

## 처음 준비 (한 번만)

Claude Code에서 마켓플레이스를 더하고 플러그인을 설치한다.

```
/plugin marketplace add anjfgkfkrh/AgentFlow
/plugin install agentflow@agentflow
```

## 1. 계획 — `/agentflow:plan <단계> <요구사항 문서>`

Opus 세션을 열고 단계 이름(띄어쓰기 없는 한 단어, 예: `login-v2`)과 요구사항 문서 경로(프로젝트 기준, 예: `docs/specs/login-v2.md`)를 붙여 부른다. plan은 요구사항을 정하지 않고, 이 문서를 읽고 개발 계획을 세운다.

- 문서 경로가 없으면 계획하지 않고 멈춘다. 다시 계획할 때(`/agentflow:plan <단계>`)는 `PLAN.md`에 적어 둔 경로를 쓴다.
- 문서만으로 작업을 나눌 수 없을 만큼 빠진 것이 많으면 빠진 것을 알려 주고 멈춘다. 작은 빈틈은 사람에게 묻고 답을 `PLAN.md`에 적는다.

1. 처음 쓰는 프로젝트면 `docs/`(SPEC·DECISIONS·STATE), `work/`, `.agentflow/models.json`, `.agentflow/permissions/`의 권한 파일 셋을 만들고 `CLAUDE.md`에 agentflow 안내 단락을, `.gitignore`에 세션마다 바뀌는 생성 파일 줄을 덧붙인다.
2. 요구사항 문서를 읽고 `work/<단계>/PLAN.md`에 목표 한 줄, 문서 경로, 작업 목록을 쓴다.
3. 작업을 **"검증 가능한 변경 하나 = 세션 하나"** 크기로 나누고 선행 순서를 정한다. 브리프를 쓰기 전에 `docs/LESSONS.md`(앞 단계들의 교훈)를 읽고, 해당 교훈은 브리프 "알려진 함정"에 옮기고 모델 배정에 쓴다.
4. 작업마다 `brief.md`를 쓴다. 수정 가능 범위, 미리 정한 판단(이유와 버린 대안 포함), 체크포인트, 완료 조건(검사 명령), 배정 모델, 권한 파일에 없는데 그 작업에 필요한 명령·접속이 들어간다. 그 작업에 필요한 요구사항은 브리프에 옮기고 근거가 된 문서의 절을 "볼 위치"에 적는다(worker는 브리프만 읽는다). 판단을 worker에게 넘기지 않는 것이 핵심이다.
5. 사람이 작업 목록과 큰 결정(라이브러리, DB 구조, 외부 서비스, API 형태, 화면 동작, 비용)을 승인한다. 작업 목록이 요구사항의 무엇을 다루고 무엇을 남기는지도 함께 본다.
6. 승인 뒤 브랜치 `af/<단계>`를 만들고 계획을 커밋한다.

## 2. 진행 — `/agentflow:run <단계>`

**새 세션**에서 부른다. run은 상태를 기억하지 않는다. `PLAN.md`의 작업 상태와 작업 폴더의 파일만 보고 움직인다.

### 작업 하나가 지나가는 길

1. **고르기:** 선행 작업이 모두 `통과`이고 상태가 `대기`인 작업.
2. **기준점 적기:** 지금 커밋을 `start-commit`에 적는다. 리뷰는 이 커밋부터의 diff를 본다.
3. **구현(worker):** 빈 컨텍스트로 시작해 브리프만 읽는다. 체크포인트마다 검사를 통과시키고 커밋한다. 끝나면 `handoff.md`(검사 결과 숫자, 브리프에 없던 결정)를 쓰고 `상태: 완료 — <경로>` 한 줄만 돌려준다. 혼자 2번 시도해도 안 되면 `report.md`에 사실만 쓰고 `상태: 보고함`.
4. **리뷰(reviewer):** 역시 빈 컨텍스트다. 브리프 범위 밖 파일을 인계 기록과 맞춰 보고, 검사 명령을 직접 다시 돌려 숫자를 확인하고, 테스트를 고쳐서 통과시키지 않았는지 본다. 결과는 넷 중 하나다.

| 결과 | 뜻 | 다음 |
|---|---|---|
| `통과` | 문제없음(reviewer가 작은 수정을 직접 고쳐 끝낸 경우 포함. 고친 것은 `review.md` "리뷰가 고친 것"에 남김) | reviewer가 다음 브리프를 맞추고 커밋. 영구 문서는 close가 반영한다. 다음 작업으로 |
| `질문` | 범위 밖 파일을 고쳤는데 인계에 기록이 없음 | worker가 `questions.md`에 사실(언제, 왜, 안 바꾸면 무엇이 깨지나)만 답하고 리뷰를 이어 감 |
| `반려(되돌리기)` | 범위 밖 변경이 불필요·실수였고 문제는 그것뿐 | worker가 그 파일만 되돌리고 다시 리뷰 |
| `반려` | 그 밖의 문제 | 진단으로 |

5. **진단(reviewer, diagnose):** 원인을 셋 중 하나로 나눈다.
   - **브리프 빈틈:** 정보나 판단이 모자랐다. 브리프를 보완하고 같은 칸으로 다시 시도한다.
   - **외부 문제:** 이전 작업의 버그나 환경 문제다. 고치고 같은 칸으로 다시 시도한다.
   - **능력 부족:** 브리프는 충분했는데 못 했다. 브리프를 사다리 다음 칸으로 올린다: `L1 → L2 → L3 → 사람`(기본 sonnet/medium → sonnet/high → opus/medium, 칸 안의 모델은 run이 고른다).

   다시 시도할 때는 새 worker가 보완된 브리프로 처음부터 한다. 이전 시도의 파일은 `attempt-<N>/`로 옮겨 둔다.

### run이 멈추고 사람을 부르는 때

- 진단이 `사람에게`를 돌려줬을 때. 같은 단계에서 브리프 보완이 이미 한 번 있었거나, 사다리 마지막 칸에서도 실패했거나, 같은 외부 문제가 되풀이되거나, 큰 결정이 필요하거나, 시도가 6번 이상일 때다.
- worker가 권한을 물었는데 run이 답할 수 없을 때. run은 권한을 대신 승인하지 않는다.
- 모든 작업이 끝났을 때. 결과 승인은 사람이 한다.

멈춘 작업은 브리프를 고치고(또는 `/agentflow:plan <단계>`로 다시 계획하고) `PLAN.md`에서 그 작업 상태를 `대기`로 되돌린 뒤 `/agentflow:run <단계>`를 다시 부른다.

### 끊겼을 때

세션이 길어지거나 끊기면 새 세션에서 `/agentflow:run <단계>`를 다시 부르면 된다. 커밋된 파일(`handoff.md`, `review.md`, 진단 줄 등)을 보고 어디까지 됐는지 판단해 이어 간다. 쓰다 만(커밋 안 된) 파일은 없는 것으로 본다.

### 하위를 띄우는 방법

- **기본: 서브에이전트.** Claude Code만 있으면 된다.
- **선택: Herdr.** 사람이 원하면 별도 터미널 세션으로 띄워 옆에서 지켜보고 끼어들 수 있다. 하위는 결과 한 줄을 작업 폴더의 `result` 파일에 쓰고 run이 읽으므로, 하네스와 상관없이 같은 방식으로 받는다.
- **codex worker와 agy reviewer는 늘 Herdr.** 위 "선택: worker를 Codex로", "선택: 작업 리뷰를 agy 모델로" 참고.

## 문제 고치기 — `/agentflow:fix`

단계 전체 리뷰 항목이나 알려진 문제를 사람이 띄운 Opus 세션이 확인하고, 영향이 큰 것만 고친다. 고친 것은 별도 리뷰어가 아니라 재현 테스트와 공통 검사로 확인한다. 절차는 `skills/fix/SKILL.md`·`skills/fix/issues.md`.

| 입구 | 언제 | 브랜치 | 합치기 |
|---|---|---|---|
| `/agentflow:fix <단계>` | 단계 전체 리뷰 뒤, 결과 승인 전 | `af/<단계>` | close가 한다 |
| `/agentflow:fix --issues <번호들>` | 언제든(예: `--issues 3,7`) | `af/fix-<날짜>`를 새로 만든다 | 사람 승인 뒤 fix가 합치고 push한다 |

- **모호한 질문 먼저:** 리뷰의 "사람에게 묻기"를 먼저 묻는다. 답은 고칠 항목이 되거나 `docs/DECISIONS.md`에 결정으로 남는다.
- **사실 확인:** 항목마다 `사실`·`아님`(근거 필수)·`실행해 봐야 앎`(사람의 단계 끝 확인으로)으로 판정한다.
- **등급:** `지금`은 요구사항대로 쓸 때 기능이 안 되거나 틀린 결과가 나오는 것. 데이터 손실·보안은 무조건 `지금`이다. 잘못 쓴 경우에만 오류가 나면 `기록(권장)`(지금 고치지 않지만 빨리 고치길 권장, 다음 plan이 따로 보인다). 그 밖은 고치는 비용이 작아도 `기록`이다.
- **고치기:** 고치기 전에 실패하는 재현 테스트를 쓰고 실패를 본 뒤 고친다. 재현 테스트가 실패하지 않아도 코드로 확인한 사실은 뒤집지 않는다. 작은 수정은 fix가 직접, 구조를 바꾸는 수정은 worker에게 맡긴다(`L1`부터, 실패하면 한 칸 올려 한 번 더).
- **기록:** `기록` 항목은 `docs/KNOWN_ISSUES.md`에 `K<번호>`로 남는다. 번호는 다시 쓰지 않는다. 다음 plan이 이번 요구사항과 겹치는 항목을 보인다.
- **결과:** 단계 끝 입구는 `work/<단계>/fix.md`(항목마다 판정·등급·커밋). 알려진 문제 입구는 따로 파일 없이 합치기 커밋 메시지에 항목별 원인·수정을 적는다. 이 입구는 close를 거치지 않으므로 합치기 전에 바뀐 동작을 `docs/SPEC.md`에, 수정 중 정한 설계 결정을 `docs/DECISIONS.md`에 직접 맞춘다.

## 3. 닫기 — `/agentflow:close <단계>`

사람이 단계 결과를 승인한 뒤 부른다. 그 단계의 run 세션은 먼저 끝낸다.

1. 문서를 점검한다. 작업 리뷰는 영구 문서를 고치지 않으므로 단계의 반영은 여기서 한 번에 한다. reviewer(Opus, `agentflow:docs-check`)가 이 단계의 변경 전체와 인계·리뷰 결정을 `docs/`의 SPEC·DECISIONS·STATE와 대조한다. STATE는 지금 모습만 남게 다시 쓰고(닫힌 단계의 "진행 중"·"close 대기"와 시도 경위는 지우고 "마지막으로 닫은 단계" 한 줄), SPEC·DECISIONS의 빠진 것을 채운다. 새 결정이 뒤집은 옛 결정에는 `→ 대체됨`을 붙인다. 의도인지 기록이 없는 차이는 고치지 않고 `work/<단계>/docs-check.md`의 "사람이 볼 것"에 적고, close가 보여 준 뒤 진행할지 묻는다.
2. 교훈을 정리한다. reviewer(Opus)가 이 단계의 인계·반려 사유·진단 줄을 `docs/LESSONS.md`의 기존 줄과 먼저 대조하고(맞으면 근거 추가, 어긋나면 바꾸고, 틀린 추정은 지움), 다른 단계에도 통하는 새 교훈을 더한다(50줄까지). `DECISIONS.md`에서 `→ 대체됨`이 붙은 옛 결정은 이 정리 결과 파일로 옮겨 보관소로 보낸다. 다음 단계의 plan이 이 파일을 읽고 해당 교훈을 브리프에 옮긴다.
3. `work/<단계>/`를 보관소(기본 `../<프로젝트>-archive`, 별도 git 저장소)로 복사한다. 파일 수가 같은지 확인한 뒤에만 프로젝트에서 지운다.
4. 보관소에 단계 목차와 전체 목차를 쓴다.
5. `af/<단계>`를 기본 브랜치에 `git merge --no-ff`로 합친다. 원격이 있으면 기본 브랜치를 push하고, 보관소에 원격이 있으면 보관소도 push한다.
7. 이 단계에서 띄운 하위 세션(아래 "세션 정리")의 제목을 모두 보이고 지울지 묻는다.

- 기본 브랜치는 `.agentflow/config.json`의 `default_branch`, 없으면 `origin/HEAD`, 그것도 없으면 `main`·`master` 가운데 있는 하나다.
- 충돌하거나 push가 거절되면 되돌리고 멈춘다. 충돌은 사람이 푼다. `--force`로 밀지 않는다. `af/<단계>` 브랜치는 지우지 않는다.
- 끊기면 같은 명령을 다시 부른다. 이미 끝난 일(문서 점검, 교훈 정리, 보관, 합치기)은 건너뛴다.

## 세션 정리

하위(Herdr로 띄운 Claude·codex worker·agy reviewer)와 plan 비평·단계 리뷰의 agy는 하네스마다 대화 기록을 남겨 "이어 하기" 목록에 쌓인다. 그래서 띄울 때마다 `scripts/sessions.py`가 그 세션을 장부 `~/.agentflow/sessions.jsonl`에 적고(`AGENTFLOW_HOME`으로 바꾼다), 정리할 때 장부에 있는 세션만 제목과 함께 보이고 묻는다. 묻지 않고 지우지 않는다.

- worker가 작업 중 직접 실행한 하네스(사실 수집 스크립트, 실제 호출 테스트)의 세션도 worker가 같은 장부에 적는다. 적지 못한 것은 `handoff.md`에 남는다.
- close는 끝에 그 단계의 세션을, `fix --issues`는 끝에 그 입구의 세션을 묻는다. 남길 번호를 적으면 그것만 남기고(장부에서는 빠진다) 나머지를 지운다.
- 그 밖에 남은 것(거절한 계획의 비평, 닫지 않은 단계)은 Claude에게 "세션 정리"를 부탁하면 `python3 <플러그인>/scripts/sessions.py list`로 모두 보이고 묻는다.
- 테스트로 세션을 띄울 때는 `AGENTFLOW_SESSION_TAG=test`를 두면 `test` 태그로 적힌다. close는 `test` 줄을 묻지 않는다. `list --tag test`·`clean --tag test`로 따로 정리한다. 직접 띄우는 테스트 세션도 `mark`(띄우기 전)·`record`(띄운 뒤)로 감싸 적는다.
- 지우기: Claude는 세션 파일, codex는 `codex delete`(그 세션의 codex 홈), agy는 `agy conversations clean`과 남는 `brain/<id>` 폴더.

## 파일은 어디에

```
프로젝트/
  CLAUDE.md                    agentflow 안내 단락 (첫 plan이 덧붙임)
  .agentflow/models.json       역할별 모델·effort, 사다리 칸별 후보, 리뷰 후보
  .agentflow/config.json       (선택) 보관소 위치(`archive_root`), 기본 브랜치(`default_branch`)
  .agentflow/permissions/      Herdr 하위 권한: common·worker·reviewer.json (사람이 고침), out/·codex/ (run이 만듦)
  AGENTS.md                    (codex·agy를 쓸 때) CLAUDE.md 프로젝트 규칙을 옮긴 것 (agents-sync)
  docs/
    SPEC.md  DECISIONS.md  STATE.md    영구 문서 — close의 문서 점검이 고친다
    LESSONS.md                 단계를 넘는 교훈 — close의 교훈 정리만 고치고, plan이 읽는다
    KNOWN_ISSUES.md            알려진 문제 — fix가 더하고 지우고, plan이 겹치는 항목을 보인다
  work/<단계>/
    PLAN.md                    작업 목록과 상태 (run이 고친다)
    plan-critique.md           (선택) plan 비평 결과
    stage-review.md            (선택) 단계 전체 리뷰 결과
    fix.md  F<n>/              (선택) 문제 고치기 결과·worker 브리프 (fix)
    lessons.md  docs-check.md  교훈 정리·문서 점검 결과 (reviewer, close 때)
    <작업>/
      brief.md                 지시서 (plan이 쓰고, 리뷰·진단이 보완)
      start-commit             리뷰 기준 커밋 (run이 쓴다)
      handoff.md               인계: 검사 결과, 브리프에 없던 결정 (worker)
      report.md                막혔을 때 사실 보고 (worker)
      questions.md             리뷰 질문과 worker의 답
      review.md                리뷰 결과 (reviewer)
      review-revert.md         같은 시도의 첫 되돌리기 리뷰
      result                   Herdr 하위의 결과 한 줄 (run이 읽고 지움, 추적 안 함)
      attempt-<N>/             이전 시도의 파일들
```

## 지키는 규칙 (권한 대신)

- worker는 브리프의 "수정 가능 범위"와 자기 작업 폴더만 고친다. 범위 밖을 고쳤으면 그 자리에서 인계에 적는다. 리뷰가 diff로 확인한다.
- 검사·포매터가 범위 밖 파일을 건드렸으면 되돌리지 않고 적는다(이미 있던 작업을 지울 수 있어서).
- 파일 삭제는 브리프 "삭제할 파일"에 정확한 경로로 적힌 것만 한다.
- 영구 문서(`docs/`)는 close가 맡긴 상위(reviewer)만 고친다. SPEC·DECISIONS·STATE는 문서 점검이 단계 결과에 맞추고, `docs/LESSONS.md`와 `docs/DECISIONS.md`의 대체된 줄 옮기기는 그 뒤의 교훈 정리가 한다. 작업 리뷰는 고치지 않는다. 예외: fix가 모호한 질문의 답을 `docs/DECISIONS.md`에, 미룬 문제를 `docs/KNOWN_ISSUES.md`에 적는다. 알려진 문제 입구는 `docs/SPEC.md`·`docs/DECISIONS.md`도 고친 동작에 맞춘다(close를 거치지 않아서).
- 확인하지 않은 것은 `(추정)`으로 표시해 넘기고, 받는 쪽은 따르기 전에 확인한다. worker의 보고(`report.md`)에서 원인 짐작은 "추정 (미확인)" 칸에 확인 방법과 함께만 쓴다.
- 커밋은 승인된 단계 브랜치(또는 fix가 만든 `af/fix-<날짜>`)에만 한다. 기본 브랜치 합치기와 push는 close와 fix의 알려진 문제 입구만 한다(둘 다 `skills/close/merge.md`).
- 하위는 결과를 **한 줄과 경로로만** 돌려준다. 긴 내용은 파일에 있으므로 run의 컨텍스트가 커지지 않는다.

## 더 자세히

- 스킬 본문: `agentflow/skills/<스킬>/SKILL.md`
- 라이선스: MIT (`LICENSE`)
