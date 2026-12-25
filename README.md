# AgentFlow

AgentFlow는 여러 회사의 AI가 서로 의심하며 함께 일하도록, 사람의 목표와 설정을 읽어 출발 전에 길을 약속하고, 근거가 깨지면 다시 탐색하는 네비게이터다. 운전대는 늘 사람이 잡는다.

이 저장소에는 그 플러그인 **agentflow**가 들어 있다. Claude Code, Codex, agy(Antigravity CLI)에서 돈다. 몸체는 AI가 읽는 지침서(`agentflow/guide*.md`, `flows/`, `roles/`, `methods/`, `runtimes/`)이고, 흐름·역할·방식·실행 환경을 블록처럼 더하고 빼고 고칠 수 있다. 스크립트는 정해진 계산(블록 찾기·형식 검사·목록, 자리별 모델 후보, 무작위 감사 뽑기, 원본 해시 비교, 저장하지 않은 변경의 장부, 하위의 권한 파일과 띄운 세션의 장부)만 한다.

- **길을 먼저 보인다.** 메인(사람이 연 세션)이 흐름을 고르고, 붙이고 뺄 블록과 자리마다 쓸 모델을 근거와 함께 제안한다. 승인해야 시작한다.
- **다른 눈이 의심한다.** 만든 AI와 보는 AI를 나누고, 원하면 다른 회사의 모델에게 맡긴다.
- **근거가 깨지면 남은 길만 다시 짠다.** 칸이 끝날 때마다 근거가 아직 맞는지 본다.
- **강제 장치는 없다.** 권한 파일은 실수를 줄이는 장치이고 보안 경계가 아니다.

요구사항 정의는 들어 있지 않다. 무엇을 만들지는 사람이 정하거나 문서로 정리해 둔다.

## 처음 준비
Claude Code에서 한 번 넣는다. Codex와 agy를 메인으로 쓰려면 아래 "Codex를 메인으로", "agy를 메인으로"를 본다.
```text
/plugin marketplace add anjfgkfkrh/AgentFlow
/plugin install agentflow@agentflow
```
새 버전은 터미널에서 `claude plugin marketplace update agentflow` 뒤에 `claude plugin update agentflow@agentflow`로 받고, Claude Code를 다시 연다.

다른 회사의 AI를 하위로 쓰려면 그 CLI를 설치하고 로그인해 둔다(`codex login`, `agy`). 하위를 터미널 창에서 지켜보려면 Herdr(`hc`)나 tmux가 있어야 한다.

## 명령과 흐름
| 명령 | 하는 일 |
| --- | --- |
| `/agentflow:start <할 일>` | 지침서를 읽고 흐름을 고른 뒤, 블록의 `when:`과 요청을 보고 붙이고 뺄 블록을 근거와 함께 제안한다. 칸마다 누가(메인·하위) 어떤 모델로 하는지 보인다. 승인하면 그 길대로 진행한다. |
| `/agentflow:add <추가·변경할 것>` | 흐름·역할·방식·실행 환경 블록이나 설정을 더하거나 고친다(`authoring.md`를 따른다). |
| `/agentflow:list` | 지금 프로젝트에 적용되는 블록·설정·자리별 모델·감사 비율과, 각각이 어느 단계에서 왔는지 보여 준다. 형식 오류도 알려 준다. |

| 흐름 | 언제 | 기본 길 |
| --- | --- | --- |
| `bug` | 되던 것이 안 되거나, 정해 둔 것과 다르게 동작할 때 | investigate → decide → branch → implement → review → lessons → merge |
| `small-change` | 정해 둔 동작이나 내용을 바꾸고 싶고, 바꿀 것이 한두 문장으로 말할 수 있는 작업 하나일 때 | decide → branch → implement → review → merge |
| `feature` | 만들거나 바꿀 것이 있고, 요구사항 문서가 있거나 작업이 여러 개이거나 한두 문장으로 말할 수 없을 때 | plan → decide → branch → (작업마다 implement → review) → decide → docs-check → lessons → merge |
| `research` | 코드는 바꾸지 않고 답이나 보고서를 원할 때 | decide → research → check-sources |

이미 작업 브랜치에서 일하는 중이면 `branch`와 `merge`는 뺀다.

예: `/agentflow:start 로그인 버튼을 누르면 500 오류가 난다` → 버그 흐름에서 출발해 실제 길과 붙이고 뺀 블록의 근거를 보이고, 승인하면 원인 조사·수정·검토·합치기를 진행한다. 칸이 끝날 때마다 근거가 아직 맞는지 보고 `FLOW.md`의 `## checks`에 적으며, 깨졌으면 남은 길만 다시 짜서 묻는다. `FLOW.md`가 없으면 커밋 메시지에, 커밋도 없으면 끝 요약에 적는다(보고서 파일이 있으면 그 끝에도).

- `/agentflow:start 목록 화면에서 날짜를 오른쪽으로 옮겨줘` → `small-change` 흐름에서 출발한다. 바꿀 것을 한 문장으로 되말해 확인받고, 구현·검토·합치기를 진행한다.
- `/agentflow:start 이 라이브러리와 대안 둘을 비교해줘` → `research` 흐름에서 출발한다. 알아볼 것과 읽어도 되는 바깥 출처를 먼저 정하고, 조사한 뒤 출처와 대조한다.
- `/agentflow:start docs/requirements/export.md 대로 내보내기 기능을 만들어줘` → `feature` 흐름에서 출발한다. 계획이 작업 목록 `PLAN.md`와 작업별 브리프를 쓰고, 승인하면 작업마다 구현·검토한다. 요구사항이 모자라면 짐작하지 않고 묻는다. 계획의 실수가 비싼 일이면 만들기 전에 계획의 빈 곳을 찾는 `critique`를, 여러 작업의 코드가 맞물리면 끝에 전체를 보는 `stage-review`와 `triage`를 붙이자고 제안한다.
- `/agentflow:add merge는 묻지 마` → 설정 `skip-confirm`을 찾아 지금 값과 새 값을 보이고, 승인하면 쓴다. 기본은 이 프로젝트에 쓰고, "늘"이나 "모든 프로젝트에서"라고 하면 사용자 설정에 쓴다.

흐름을 쓰며 바꾼 것은 끝에서 저장할지 묻고, 저장하지 않은 변경은 `~/.agentflow/changes.jsonl`에 남는다. 같은 프로젝트의 같은 흐름에서 같은 변경이 또 나오면 메인이 저장을 권한다.

방식은 메인이 추천하고 일하는 자리가 고른다. 하나도 안 써도 역할의 결과만 내면 된다. 자리 기록에 추천받고 안 쓴 방식은 조건이 맞았든 아니든 `methods-skipped:`에 근거를, 정의된 방식을 하나도 안 썼으면 `methods: none`에 한 일과 근거를 적는다.

흐름이 끝났을 때 `work/<이름>/`을 만들었으면 늘 보관소(`archive_root`, 없으면 `../<프로젝트>-archive`)로 옮긴다.

## 대화에서 묻는 것
명령을 허락하는 창에 답한 것은 아래 승인을 대신하지 않는다.
- **길:** 시작할 때 제안한 길. 칸마다 어떤 모델이 하는지 보인다.
- **다른 회사로 보내기:** Codex나 agy가 메인이면 받는 회사를 길에 적고, 승인을 받은 뒤에 보낸다. Claude Code가 메인이면 회사를 따로 적지 않는다. 길에 적힌 모델을 보고 승인한다.
- **합치기:** 기본 브랜치에 합치기 직전. 이번 흐름에서 묻지 말라고 했거나 `skip-confirm`에 `merge`를 넣었으면 묻지 않는다.

push나 배포처럼 되돌리기 어려운 다른 일도 직전에 묻는다. 커밋은 따로 묻지 않는다. 커밋 전에 보고 싶으면 시작할 때 말한다: `/agentflow:start … 커밋하기 전에 물어봐 줘`. 그러면 바뀐 파일과 검토 결과를 보이고 한 번 묻는다.

## 블록과 설정
### 블록을 찾는 세 단계
같은 이름이 여러 곳에 있으면 앞의 것이 이긴다.
1. **project:** `<프로젝트>/.agentflow/`
2. **user:** `$AGENTFLOW_HOME`(기본 `~/.agentflow`). 없으면 건너뛴다.
3. **base:** 플러그인에 들어 있는 기본 블록

빼고 싶은 블록은 같은 이름의 파일을 만들어 내용을 `disabled` 한 단어만 쓴다. 블록마다 `when:` 한 줄(언제 쓰는가)이 있고, 합쳐진 목록은 `python3 <플러그인>/scripts/check_blocks.py catalog <프로젝트>`로 본다.

아래 단계의 블록을 덮어쓴 블록에는 원본의 단계와 해시를 `based-on:` 줄로 적는다. 원본이 바뀌었거나(`changed`) 없어졌으면(`gone`) `/agentflow:start`가 `stale` 알림으로 알려 주고, 바뀐 내용을 가져올지는 사람이 정한다(검사 오류는 아니다).

### 설정 `config.json`
`.agentflow/config.json`(또는 `~/.agentflow/config.json`)에 쓴다.
- `audit-rate`: 끝난 일 중 무작위로 뽑아 다시 보는 비율. 기본 0(꺼짐). 켜려면 `"audit-rate": 0.1`처럼 쓴다.
- `runtime`: 자식을 띄울 실행 환경 이름(예: `herdr`, `tmux`, `headless`). 없거나 그 환경이 자식의 AI를 못 띄우면 `when:` 줄로 고른다.
- `archive_root`: 끝난 `work/<이름>/`을 옮길 보관소 폴더.
- `default_branch`: 기본 브랜치.
- `skip-confirm`: 묻지 않고 넘어갈 확인 목록. 예: `["merge", "push"]`. 되돌리기 어려운 일은 기본이 묻는 것이다.
- `api-cost-limit`: 흐름 한 번에 쓰는 API 비용 한도(달러). 없으면 첫 유료 호출 전에 한 번 묻고, 있으면 넘기 전에 묻는다. 구독 사용량은 많이 쓰는 일 직전에만 묻는다.

### 모델: `models.json`의 `seats`
자리(`think`·`build`·`check`)별 모델 후보를 `seats`에 적는다. 후보는 사람이 정하고, 메인은 그중에서 제안한다. 메인은 사람이 연 세션이라 적지 않는다.
```json
{
  "codex": {"model": "gpt-6.2-sol"},
  "seats": {
    "build": {
      "L1": [{"model": "sonnet", "effort": "medium"}, {"model": "codex", "effort": "medium"}],
      "L2": [{"model": "opus", "effort": "medium"}]
    },
    "check": {"L1": [{"model": "agy:gemini-4-neon-medium"}, {"model": "opus", "effort": "medium"}]}
  }
}
```
- `L1`에서 시작하고, 능력이 모자라면 다음 칸으로 올리자고 제안한다. 한 칸에 후보가 여럿이면 남은 구독 사용량을 보고 고르며, 볼 수 없으면 앞의 것을 쓴다.
- 적지 않은 자리는 다음 단계(사용자, 플러그인)의 값을 쓴다.
- `seats`가 없는 옛 모양 파일도 대응하는 자리로 바꿔 읽는다(`work.ladder`→`build`, `review`→`check`, `plan`→`think`).

### 다른 회사의 AI를 하위로
`models.json`의 자리 후보에서 `model`을 `codex`(실제 모델 이름은 `codex.model`)나 `agy:<모델>`(목록은 `agy models`)로 둔다. `/agentflow:add check는 codex로`처럼 말해도 된다. 메인 세션을 Herdr나 tmux 안에서 열면 하위가 따로 된 터미널에 뜨고(tmux에서는 `tmux switch-client -t '=<이름>'`으로 본다), 밖에서 열면 터미널 없이(`headless`) 뒤에서 돈다. `headless` 하위는 옆에서 지켜볼 수 없고, 허락되지 않은 일은 창을 띄워 묻는 대신 `blocked`로 돌아온다. 둘 다 그 회사로 프로젝트의 코드가 전송된다.

프로젝트 규칙은 `AGENTS.md`에 두고 `CLAUDE.md`에는 `@AGENTS.md` 한 줄과 Claude만의 줄을 두면 세 AI가 같은 규칙을 읽는다. `CLAUDE.md`에만 있으면 메인이 하위에게 그 파일을 읽으라고 넘긴다.

### 권한 파일
Herdr, tmux, `headless`로 띄우는 하위의 권한이다. 사람이 `<프로젝트>/.agentflow/permissions/`(모든 프로젝트는 `~/.agentflow/permissions/`)에서 고치고, 없으면 플러그인 기본값을 쓴다. 같은 이름의 파일은 합치지 않고 통째로 바꾸므로, 플러그인의 `permissions/`에서 복사해 고친다. 메인과 같은 AI의 서브에이전트에는 적용되지 않는다(메인 세션의 권한을 쓴다).

`common.json`은 모든 역할에 쓰이고, 역할 파일은 한 단계 안에서 이 순서로 처음 있는 것 하나를 쓴다.

| 역할 | 찾는 순서 |
| --- | --- |
| `implement` | `implement.json` → `worker.json`(옛 이름) |
| 그 밖 | `<역할>.json` → `review.json` → `reviewer.json`(옛 이름) |

프로젝트에 이 가운데 하나라도 있으면 사용자 단계의 역할 파일은 읽지 않으므로, 거기 적은 금지도 걸리지 않는다. `common.json`도 따로 같은 방식이다.
```json
{ "commands": { "allow": ["docker compose"], "deny": ["git push", "sudo", "rm -rf"] },
  "read": { "deny": [".env", "secrets/"] }, "write": { "deny": ["infra/"] },
  "network": { "allow": ["api.example.com", "**.example.org"], "deny": [] } }
```
- **명령**은 앞 단어로 적는다(`*`·셸 기호 없이). **경로**는 프로젝트 루트 기준의 정확한 파일이나 폴더(`/`로 끝)다.
- **접속**은 호스트만 적는다(`https://`·경로·포트 없이). `*.`은 하위 도메인만, `**.`은 그 호스트와 하위 도메인이다. codex 하위는 적힌 호스트만 열리고, 없으면 네트워크가 없다. agy는 그 호스트의 하위 도메인까지 열린다. claude와 agy 하위는 적지 않은 주소에도 닿는다.
- **판정:** `allow`는 묻지 않고 실행하고, `deny`는 거부한다. 그 밖은 그 AI의 자동 판단에 맡긴다. 읽기·쓰기는 원래 허용이고 `deny`만 적는다.
- **합치기:** 역할 파일이 `common.json`의 `deny`와 같은 항목을 허용하면 그 역할에서는 풀린다. 하위 하나가 여러 역할을 맡으면 하나라도 금지한 것은 금지다.
- 작업 하나에만 필요한 것은 브리프의 `## commands needed`·`## hosts needed`로 더한다. `deny`는 풀지 못한다.
- codex 하위의 허용된 명령은 샌드박스 밖에서 돈다. 로컬 DB나 ssh처럼 내 컴퓨터가 필요한 것은 접속이 아니라 명령으로 허용한다.
- **알려진 빈틈:** 허용한 인터프리터(`python3` 등)로 읽기 금지를 피할 수 있다. codex 하위에는 읽기 금지가 걸리지 않는다.

### 프로젝트 `.gitignore`에 더할 줄
agentflow가 일하며 만드는 파일은 git에 올리지 않고, 프로젝트가 만든 블록만 올려 공유한다. 처음 파일을 만들 때 메인이 더할지 묻는다.
```text
work/
.agentflow/*
!.agentflow/flows/
!.agentflow/roles/
!.agentflow/methods/
!.agentflow/runtimes/
```
0.27.0 전의 명령을 쓰던 프로젝트에는 `CLAUDE.md`의 `agentflow:start` 단락과 git이 추적하는 `work/`·`.agentflow/` 파일이 남아 있을 수 있다. 그 명령은 이제 없다. 메인이 이 흔적을 보면 치울지 한 번 묻는다.

## 메인으로 쓰는 AI
### Codex를 메인으로
메인은 Claude Code 말고 Codex CLI도 된다. Codex에 플러그인을 한 번 넣는다.
```sh
codex plugin marketplace add anjfgkfkrh/AgentFlow
codex plugin add agentflow@agentflow
```
- 부를 때는 `/` 대신 `$`를 쓴다: `$agentflow:start 로그인 버튼을 누르면 500 오류가 난다`
- 그때의 플러그인을 복사해 넣는다. 새 버전은 `codex plugin marketplace upgrade agentflow` 뒤에 `codex plugin add agentflow@agentflow`를 다시 해서 받는다.
- 승인 창이 자주 뜬다. Codex의 샌드박스가 git 커밋, `~/.agentflow` 쓰기, 하위 띄우기를 막아서 하나씩 묻기 때문이다. 줄이는 길은 둘이고 사람이 고른다: `codex --approve-for-me`로 열어 자동 검토가 대신 답하게 하거나, 자기 Codex 폴더의 `rules/`에 허용 규칙을 적는다. 어느 쪽이든 아래 "대화에서 묻는 것"은 그대로 묻는다.
- 자동 검토는 코드를 다른 회사의 AI로 보내는 것을 막을 수 있다. 메인이 길을 제안할 때 받는 회사를 적으므로, 그 제안을 승인하면 된다.

### agy를 메인으로
Antigravity CLI(`agy`)도 메인이 된다. agy에 플러그인을 한 번 넣는다.
```sh
git clone https://github.com/anjfgkfkrh/AgentFlow.git
agy plugin install AgentFlow/agentflow
```
- 부를 때는 Claude Code처럼 `/`를 쓴다: `/agentflow:start 로그인 버튼을 누르면 500 오류가 난다`
- 그때의 플러그인을 `~/.gemini/config/plugins/agentflow`에 복사해 넣는다. 새 버전은 받아 둔 폴더에서 `git pull`을 하고 `agy plugin install`을 다시 해서 받는다.
- agy의 셸은 샌드박스에서 돈다. 스크립트, git 커밋, 하위 띄우기 같은 명령은 메인이 샌드박스 밖에서 돌리겠다고 명령마다 청한다. `agy --mode auto`로 열면 이런 명령은 보통 창 없이 지나간다. 창이 뜨든 안 뜨든 아래 "대화에서 묻는 것"은 그대로 묻는다.
- **권하는 설정:** `~/.gemini/antigravity-cli/settings.json`의 `permissions.allow`에 `read_file(<자기 홈의 절대 경로>/.agentflow)` 한 줄을 더한다. 파일을 통째로 바꾸지 말고 있는 목록에 더한다. `~` 대신 절대 경로를 쓴다.
  ```json
  {"permissions": {"allow": ["read_file(/home/<이름>/.agentflow)"]}}
  ```
  이 줄은 샌드박스에서 그 폴더를 읽게만 한다(쓰기는 안 된다). 없어도 돈다. 다만 안에서 돌린 스크립트가 사용자 설정을 못 읽어 멈추고, 메인이 밖에서 다시 돌린다.

## 기록과 문서
### 문서 기준 커밋 `docs-base`
`.agentflow/docs-base`는 `docs/`의 설명 문서를 마지막으로 점검하기 시작한 때의 커밋 한 줄이다. 그 뒤로 코드가 바뀌었거나 기준을 모르면 메인이 문서 점검(`docs-check`)을 붙이자고 하며(`feature`에는 이미 있다), 넣기 / 지금 문서가 맞다고 표시(지금 커밋을 기준으로 적음) / 이번엔 안 함 중 하나로 답한다. 기준을 모르면 이번 일이 바꾼 것만 볼지(일을 시작하는 커밋을 기준으로 적음), 문서 전체를 코드와 맞춰 볼지도 묻는다. `feature`에서도 묻는다.

### 띄운 세션 정리
하위로 띄운 Claude·codex·agy는 하네스마다 대화 기록을 남겨 "이어 하기" 목록에 쌓인다. 그래서 띄울 때마다 `scripts/sessions.py`가 장부 `~/.agentflow/sessions.jsonl`에 적고, 흐름이 끝나면 장부에 있는 세션만 제목과 함께 보이고 지울지 묻는다. 묻지 않고 지우지 않는다.
- codex·agy 세션 가운데 다른 폴더에서 연 것과 서브에이전트로 확인되는 것은 장부에 적지 않는다.
- 하위가 작업 중에 직접 띄운 AI 세션(테스트, 스크립트)도 하위가 같은 장부에 적는다. 적지 못한 것은 자리 기록에 남는다.
- 남은 것은 "세션 정리"를 부탁하면 `python3 <플러그인>/scripts/sessions.py list`로 모두 보이고 묻는다.
- 테스트로 띄울 때는 `AGENTFLOW_SESSION_TAG=test`를 둔다. 흐름의 끝에서는 묻지 않고, `list --tag test`로 따로 정리한다.

### 파일은 어디에
```text
<프로젝트>/
  AGENTS.md, CLAUDE.md       프로젝트 규칙
  docs/                      SPEC·DECISIONS·STATE·LESSONS·KNOWN_ISSUES (있으면 읽고, 역할이 정한 때에만 고친다)
  .agentflow/
    flows/ roles/ methods/ runtimes/   프로젝트가 만든 블록 (git에 올린다)
    config.json  models.json  permissions/   설정 (git에 올리지 않는다)
    docs-base                문서를 마지막으로 점검한 커밋
  work/<이름>/               진행 중인 일의 FLOW.md·PLAN.md·브리프·자리 기록 (끝나면 보관소로)
<보관소>/<이름>/             끝난 일의 기록. 목차는 INDEX.md
~/.agentflow/                모든 프로젝트에 쓰는 블록과 설정, 세션 장부, 저장하지 않은 변경
```

## 라이선스
MIT (`LICENSE`)
