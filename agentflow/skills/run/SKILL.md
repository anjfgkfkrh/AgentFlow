---
name: run
description: 승인된 단계의 작업을 PLAN.md 순서대로 worker·reviewer에게 맡기며 진행할 때 사용한다. 사람이 새 세션에서 단계 이름과 함께 부른다.
argument-hint: <단계>
---

# agentflow:run: 단계 진행

판단하지 않는다. 판단은 reviewer가 한다. run은 맡기기, 결과 한 줄 읽기, `PLAN.md` 갱신·커밋만 한다.

이 스킬 폴더의 파일(`codex.md`)은 Read 도구가 아니라 Bash `cat "<스킬 폴더>/<파일>"`로 읽는다. 플러그인은 프로젝트 밖에 있어서 Read 도구는 권한을 묻고, Bash 읽기는 auto 모드에서 묻지 않는다.

입력은 `$ARGUMENTS`의 단계 이름이다. 진행 상태는 `work/<단계>/PLAN.md`의 작업별 상태와 작업 폴더의 파일뿐이다. 긴 내용은 파일에 있으므로 읽지 않고 한 줄과 경로만 받는다.

## 모델 확인 (시작할 때 한 번)
`.agentflow/models.json`(없으면 `${CLAUDE_PLUGIN_ROOT}/models.json`)의 `run` 값과 지금 세션의 모델을 비교한다. 다르면 "설정은 <모델>, 지금 세션은 <모델>입니다"라고 경고하고, 이대로 진행할지 `/model <설정 모델>`로 바꾼 뒤 다시 `/agentflow:run <단계>`를 부를지 사람에게 묻는다. 답을 받기 전에는 진행하지 않는다. 설정 effort가 `기본`이 아니면 `/effort <값>`도 함께 안내한다.

## 지시문 형식
- worker: 1줄 `agentflow: role=work task=<작업 폴더> attempt=<번호> tier=<모델>/<effort|기본>`, 2줄 `작업 폴더: <경로>`, 되돌리기만 3줄 `되돌리기: <review.md 경로>`
- reviewer: 1줄 `agentflow: role=<review|diagnose> task=<작업 폴더> attempt=<번호> tier=<models.json의 review 또는 diagnose 모델>/<effort|기본>`, 2줄 `작업 폴더: <경로>`, 3줄 `스킬: agentflow:review` 또는 `스킬: agentflow:diagnose`
- `task=`는 프로젝트 루트 기준 상대 경로 `work/<단계>/<작업>`만 쓴다(절대 경로 금지). `tier=`는 브리프 `모델:` 줄의 값 그대로다(소문자 모델, effort가 `기본`이면 `기본`).

## 한 줄 읽기
하위의 한 줄(Herdr는 `<hc …>` 꼬리표 안의 글)은 앞머리만 읽는다: `상태: <완료|보고함> — <경로>`, `결과: <통과|반려|반려(되돌리기)|질문> — <경로>`, `진단: <브리프 빈틈|외부 문제|능력 부족|사람에게> — <경로>`. 경로 뒤에 덧붙은 말은 읽지 않고, 그것으로 멈추거나 순서를 바꾸지 않는다. 앞머리가 이 꼴이 아니면 그 하위에게 한 번만 형식대로 다시 보내 달라고 한다(Herdr는 hc send, 서브에이전트는 SendMessage). 그래도 아니면 멈추고 사람에게 묻는다.

## 반복 절차 (작업 하나씩)
0. 현재 브랜치가 `af/<단계>`가 아니면 작업 트리가 깨끗할 때 `git switch af/<단계>`를 한다. 깨끗하지 않으면 멈추고 사람에게 묻는다.
1. 다음 작업을 고른다: 선행이 `통과`이고 상태가 `대기`인 것. 없으면 7번으로.
2. 작업 폴더에 `start-commit`이 없을 때만 `git rev-parse HEAD` 결과를 그 파일에 쓴다. 있으면 덮어쓰지 않는다.
3. 새 worker를 맡긴다. 이전 시도 번호 N이 1 이상이면 먼저 작업 폴더의 `handoff.md`·`report.md`·`review.md`·`review-revert.md`·`questions.md` 중 있는 것을 `attempt-<N>/`으로 옮기고 커밋한다(3번으로 오는 새 worker는 모두 새 시도다. 같은 시도를 잇는 것은 5번의 되돌리기 새 worker뿐이다). `brief.md`의 `모델:`·`effort:` 줄을 읽어 `agentflow:worker`를 백그라운드로 맡긴다(effort가 `기본`이면 effort는 넘기지 않는다). `모델:`이 `codex`면 대신 이 스킬 폴더의 `codex.md`대로 Herdr로 띄운다(5번의 되돌리기 새 worker도 같다). `PLAN.md` 상태를 `진행`, `시도`를 N+1로 고치고, `모델/effort` 칸을 브리프 값(`<모델> / <effort>`)으로 맞춘다(진단이 단계를 올렸으면 여기서 바뀐다).
4. 한 줄(`상태: 완료|보고함 — 경로`)을 받으면 `PLAN.md`를 고치고 커밋한다. `완료`면 worker를 끝내지 않는다(리뷰가 그 worker에게 물을 수 있다). `보고함`이면 상태 `보고`로 고치고 6번으로.
5. `agentflow:reviewer`(`스킬: agentflow:review`)에게 작업 폴더를 맡긴다. 모델·effort는 `models.json`의 `review` 값이다(effort `기본`이면 넘기지 않는다).
   - `결과: 질문 — <questions.md 경로>`: 살아 있는 그 worker에게 SendMessage로 `questions.md` 경로를 보내 답이 써지길 기다린 뒤, 같은 reviewer를 SendMessage로 다시 깨운다. worker가 이미 없으면 reviewer에게 "하위 없음"이라고 알린다. `PLAN.md` 상태는 `질문`.
   - `결과: 통과 — …`: 상태 `통과`로 고치고 커밋한 뒤 1번으로. (다음 브리프 수정·커밋은 reviewer가 했다. 영구 문서는 close의 문서 점검이 고친다.)
   - `결과: 반려(되돌리기) — <review.md 경로>`: 작업 폴더에 `review-revert.md`가 이미 있으면(reviewer가 첫 되돌리기 리뷰를 옮겨 둔 것, 곧 이번 시도의 두 번째) 되돌리지 않고 상태 `반려`로 6번으로 간다. 없으면 진단 없이 같은 worker에게(Herdr는 hc send, 서브에이전트는 SendMessage) `review.md` 경로를 보내 되돌리고 다시 한 줄 보고하라고 한다. worker가 이미 없으면 같은 시도를 이어 가는 새 worker를 맡긴다. 되돌리기 새 worker는 파일을 옮기지 않고 `시도`도 그대로 둔다(`handoff.md`가 작업 폴더에 남아야 재리뷰가 범위 밖 기록·검사 결과와 대조한다). 모델·effort는 `brief.md`의 `모델:`·`effort:` 줄, 지시문은 `attempt=<지금 시도 번호>`, 셋째 줄 `되돌리기: work/<단계>/<작업>/review.md`. 상태는 `되돌리기`. 보고를 받으면 5번을 다시 한다.
   - `결과: 반려 — …`: 상태 `반려`, 6번으로.
   - 질문에 답한 뒤 다시 깨운 reviewer의 한 줄도 이 분기를 따른다.
6. `agentflow:reviewer`(`스킬: agentflow:diagnose`)에게 `models.json`의 `diagnose` 모델·effort로 맡긴다. 상태 `보고`(하위 보고) 또는 `반려`일 때다.
   - `진단: 사람에게 — …`이면 상태 `사람`으로 고치고 멈춘 뒤 사람에게 요약한다. 요약에 할 일을 쓴다: `brief.md`를 고치고(또는 `/agentflow:plan <단계>`로 다시 계획하고) 그 작업의 `PLAN.md` 상태를 `대기`로 되돌린 뒤 `/agentflow:run <단계>`를 다시 부른다. `시도`는 이어서 센다.
   - 아니면 보완된 `brief.md`의 `모델:`·`effort:`로 3번부터 새 worker를 맡긴다.
7. 모든 작업이 `통과`면 멈추고 사람에게 요약한다. 작업마다 상태·시도·`review.md` 경로만 쓴다. 읽지 않은 내용은 말하지 않는다. 결과 승인과 `/agentflow:close <단계>`는 사람이 한다.

## 멈추고 사람에게 묻는 경우
올릴지는 diagnose가 정한다(재시도 횟수·opus 단계·큰 결정 판단 포함). run은 다음 경우에만 멈춘다.
- diagnose가 `진단: 사람에게`를 돌려줬을 때
- 하위가 권한을 물었는데 run이 답할 수 없을 때. 권한을 대신 승인하지 않는다.
- 모든 작업이 끝났을 때, 또는 0번에서 브랜치를 바꿀 수 없을 때
- 다시 보내 달라고 한 뒤에도 한 줄의 앞머리가 형식이 아닐 때
- 브리프 `모델:`이 `codex`인데 `HC_TERMINAL_ID`가 없을 때(codex worker는 Herdr로만 띄운다)

한 줄에 덧붙은 말로는 멈추지 않는다(예: 리뷰어가 다른 작업에 사람 결정이 필요하다고 덧붙여도 그 작업은 순서대로 맡기고, 판단은 diagnose가 한다).

## 다시 시작
새 세션에서 같은 단계로 부르면 `PLAN.md` 상태와 작업 폴더 파일만 보고 이어 간다(0번 먼저). 아래에서 `review.md`와 진단 줄은 커밋된 것만 센다(`git status --porcelain`에 변경으로 보이면 끊긴 하위가 쓰다 만 것이니 없는 것으로 본다). reviewer·diagnose는 결과의 일을 마친 뒤 이 파일을 마지막에 써서 한 커밋에 넣으므로, 커밋돼 있으면 그 일도 끝난 것이다.
- `진행`: 위에서부터 처음 맞는 것을 따른다.
  - `review.md`가 `결과: 반려(되돌리기)`이면 `되돌리기` 갈래를 따른다(상태도 `되돌리기`로). reviewer가 쓰고 run이 상태를 바꾸기 전에 끊긴 것이다
  - `review.md`가 `결과: 통과`·`결과: 반려`이면 리뷰는 끝났다. 다시 리뷰하지 않는다. 5번의 그 분기를 따른다
  - `report.md`가 있거나 `handoff.md`가 `상태: 보고함`이면 진단(6번)부터, `handoff.md`가 `상태: 완료`이면 리뷰(5번)부터, 둘 다 없으면 새 worker(3번)
- `질문`: 위에서부터 처음 맞는 것을 따른다.
  - `review-revert.md`와 `review.md`가 둘 다 있으면: `되돌리기` 갈래를 따른다
  - `review.md`가 있고 `handoff.md`에 `— 되돌림` 표시가 없으면: 질문 뒤 reviewer가 쓴 결과다. `진행` 갈래의 첫 두 줄을 따른다
  - 그 밖: reviewer(review)를 "하위 없음"으로 다시 부른다(되돌린 뒤 재리뷰가 질문했다면 첫 `review.md`는 그대로 두면 reviewer가 옮긴다)
- `반려`·`보고`: 브리프 "알려진 함정"에 `시도 <지금 시도>` 진단 줄이 있으면 진단은 끝났다(다시 진단하면 자기 줄을 보고 잘못 올린다). 그 줄 끝이 `→ 사람에게`이면 상태 `사람`으로 멈추고 6번처럼 요약하고, 아니면 3번(새 worker)부터. 없으면 진단(6번)부터
- `되돌리기`: 작업 폴더 파일로 갈 곳을 정한다. 위에서부터 처음 맞는 것을 따른다.
  - `report.md`가 있으면: 되돌리기 worker가 `보고함`으로 끝난 것이다. 상태 `보고`로 6번부터
  - `review-revert.md`가 있고 `review.md`가 `결과: 통과`·`결과: 반려`이면: 재리뷰가 이미 끝났다. 다시 리뷰하지 않는다. 5번의 그 분기를 따른다
  - `review.md` 없이 `review-revert.md`만 있으면: 되돌리기는 끝났고 재리뷰가 옮긴 뒤 끊긴 것이다. 5번(리뷰)부터
  - `review-revert.md`와 `결과: 반려(되돌리기)`인 `review.md`가 둘 다 있으면: 두 번째 되돌리기다. 상태 `반려`로 6번부터
  - `handoff.md`에 `— 되돌림`으로 끝나는 `- 범위 밖:` 줄이 있으면: worker가 되돌리기를 커밋한 뒤 표시한 것이다(재리뷰 전에 끊김). 다시 되돌리지 않고 5번(리뷰)부터
  - 그 밖: 5번의 되돌리기 새 worker처럼(파일을 옮기지 않고 `시도` 그대로) 3줄 `되돌리기: <review.md 경로>`를 넣어 맡기고 5번을 다시 한다
- `사람`: 사람이 상태를 `대기`로 되돌리기 전에는 건드리지 않는다. 되돌리면 1번부터 이어 가고 `시도`는 이어서 센다.

## Herdr로 띄우기 (선택)
`HC_TERMINAL_ID`가 있고 사람이 원할 때만 쓴다(codex worker는 늘 이 방법이고, 띄우는 명령은 `codex.md`). hc 이름은 a-z 0-9 - _ . 만 되므로 작업 ID를 소문자로 쓴다. 지시를 모두 첫 프롬프트에 넣는다(`hc send`로 보낸 글은 슬래시 명령이 되지 않는다).
```
hc run --bg --name <작업 소문자> --cwd <프로젝트> claude --model <모델> [--effort <e>] --permission-mode auto "/agentflow:work <작업 폴더>
<표시 줄>
작업 폴더: <경로>
[되돌리기: <review.md 경로>]
끝나면 스킬이 정한 마지막 한 줄을 글자 그대로, 덧붙이는 말 없이 hc send <run의 $HC_TERMINAL_ID 값> \"<그 한 줄>\"로 보내라."
hc wait --children any
```
- 하위는 run의 자식이라 run 세션이 끝나면 함께 끝난다(`--outlive-parent`는 쓰지 않는다). 그래서 다시 시작할 때 옛 하위가 남아 같은 파일을 만지지 않는다.
- 하위는 늘 `--permission-mode auto`로 띄운다. run은 권한을 대신 승인하지 않으므로 기본 모드면 하위가 권한 질문마다 멈춘다.
- 하위의 `$HC_TERMINAL_ID`는 하위 자신의 주소다. run이 자기 `$HC_TERMINAL_ID` 값을 글자 그대로 문장에 넣는다.
- `[되돌리기: …]` 줄은 되돌리기 새 worker일 때만 넣는다. 표시 줄은 하위가 무시하지만 이 줄은 따른다.
- reviewer도 같은 형식이다. 첫 줄은 `/agentflow:review <작업 폴더>` 또는 `/agentflow:diagnose <작업 폴더>`, `--model`·`--effort`는 `models.json`의 `review`·`diagnose` 값. 첫 줄 뒤의 줄은 `$ARGUMENTS`에 함께 들어가지만 스킬은 첫 단어만 쓴다.
- `질문`: `hc send <worker 주소> "<questions.md 경로>에 사실만 답하고 다시 한 줄 보고"`, 보고를 받으면 `hc send <reviewer 주소>`로 이어 가게 한다. `반려(되돌리기)`도 같은 worker에게 `hc send`로 맡기고, 보고를 받으면 새 reviewer로 5번을 다시 한다.
- 처음 쓰는 폴더는 신뢰 창이 뜬다. 사람이 넘긴다.
- 끝내기는 run만 한다. 하위가 스스로 `hc kill` 하지 않는다. 한 줄을 받을 때마다 아래대로 `hc kill <주소>` 한다.
  - reviewer를 살려 두는 것은 `질문`뿐이다. `결과: 질문`은 reviewer의 마지막 한 줄이 아니다. `통과`·`반려`·`반려(되돌리기)`·`진단…`을 받으면 그 reviewer를 끝낸다(`review.md`는 이미 다 썼다).
  - worker는 리뷰 결과가 나올 때까지 살려 둔다. `완료`는 worker를 끝내는 때가 아니다(리뷰가 `질문`·`반려(되돌리기)`를 내면 그 worker에게 맡긴다). 리뷰 `통과`, `반려`, 두 번째 `반려(되돌리기)`(6번으로 간다)를 받거나 worker가 `보고함`을 보내면 그 worker를 끝낸다.

## 하지 않는 것
코드 읽기, 판단, 권한 대신 승인, 기본 브랜치 merge·push.
