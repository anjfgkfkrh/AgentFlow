---
name: close
description: 사람이 단계 결과를 승인한 뒤 문서를 점검하고 교훈을 정리하고, work/<단계>/를 보관소로 옮겨 보관 목차를 쓰고, 단계 브랜치를 기본 브랜치에 합쳐 원격이 있으면 push할 때 사용한다.
argument-hint: <단계>
---

# agentflow:close: 단계 보관과 합치기

사람이 단계 결과를 승인했을 때만 쓴다. `$ARGUMENTS`는 단계 이름이다. 단계 폴더나 보관 위치가 이상하면 한국어로 이유를 말하고 멈춘다. `rm -rf`는 쓰지 않는다. 이 스킬 폴더의 `merge.md`는 Read 도구가 아니라 Bash `cat "<스킬 폴더>/merge.md"`로 읽는다(플러그인은 프로젝트 밖이라 Read 도구는 권한을 묻는다). 아래에서 "작업 트리가 깨끗하다"는 `git status --porcelain --untracked-files=no`가 비어 있다는 뜻이다(결과 파일 `result`는 plan이 `.gitignore`에 넣어 추적하지 않는다).

## 모델 확인 (시작할 때 한 번)
`.agentflow/models.json`(없으면 `${CLAUDE_PLUGIN_ROOT}/models.json`)의 `close` 값과 지금 세션의 모델을 비교한다. 다르면 "설정은 <모델>, 지금 세션은 <모델>입니다"라고 경고하고, 이대로 진행할지 `/model <설정 모델>`로 바꾼 뒤 다시 `/agentflow:close <단계>`를 부를지 사람에게 묻는다. 답을 받기 전에는 진행하지 않는다. 설정 effort가 `기본`이 아니면 `/effort <값>`도 함께 안내한다.

## 기본 브랜치와 다시 부르기 (모델 확인 다음, 절차 전에)
- 기본 브랜치를 정한다. `.agentflow/config.json`의 `default_branch`가 있으면 그것이다. 없으면 `git symbolic-ref --short refs/remotes/origin/HEAD`의 값에서 `origin/`을 뗀 것이다(`origin/main` → `main`). 그것도 없으면 로컬 브랜치 `main`·`master` 가운데 하나만 있을 때 그것이다. 정할 수 없으면 묻는다. 아래 `<기본 브랜치>`는 이 이름이다.
- 보관소를 정한다: `.agentflow/config.json`의 `archive_root`, 없으면 `../<프로젝트 이름>-archive`.
- 끊긴 close를 다시 부른 것인지 본다(절차 1번의 "없으면 멈춘다"보다 먼저 본다).
  - 보관이 끝났는지는 지금 체크아웃이 아니라 단계 브랜치로 본다: `git ls-tree -d af/<단계> work/<단계>`가 비어 있고(단계 브랜치에서 지웠다) 보관소에 `<단계>/`가 있으면 보관은 끝났다.
  - 보관이 끝났고 `git merge-base --is-ancestor af/<단계> <기본 브랜치>`가 참이면 합치기까지 끝났다. 아래 13번(push)으로 간다. 참이 아니면 아래 12번(합치기)으로 간다.
  - 보관이 끝나지 않았으면 절차 0번부터 한다. 사람이 close 전에 단계 브랜치를 미리 합쳐 두었어도(0.8.0 전에는 사람이 합쳤다) 그렇다. 문서 점검·교훈 정리·보관을 하고 12번에서 그 뒤 커밋을 다시 합친다.

## 절차
0. 현재 브랜치가 `af/<단계>`가 아니면 작업 트리가 깨끗할 때 `git switch af/<단계>`를 한다. 깨끗하지 않으면 멈추고 사람에게 묻는다.
1. `work/<단계>/`가 있는지 확인한다. 없으면 멈춘다. 그 단계의 run 세션이 아직 열려 있으면 먼저 끝내 달라고 사람에게 말한다.
2. 보관소에 `<단계>/`가 이미 있으면 멈춘다(문서 점검보다 먼저 본다). 보관소 경로가 없으면 만들고 `git init` 한 뒤 `git commit --allow-empty -m "보관소 시작"`으로 첫 커밋을 해 둔다.
3. 문서 점검을 맡긴다. 교훈 정리보다 먼저 한다(문서 점검이 DECISIONS의 뒤집힌 옛 결정에 `→ 대체됨`을 붙이고, 교훈 정리가 그 줄을 보관으로 옮긴다). `work/<단계>/docs-check.md`가 커밋돼 있으면 점검은 끝났으니 맡기지 않는다. `git status --porcelain docs/SPEC.md docs/DECISIONS.md docs/STATE.md`에 변경이 있는데 `work/<단계>/docs-check.md`가 작업 트리에 없으면 사람이 직접 고친 것일 수 있다(문서 점검은 `docs/`를 고치기 전에 그 파일부터 쓴다). 이때는 맡기지 않고 멈춰 어느 파일인지 말하고, 그 변경을 커밋할지 버릴지 사람에게 묻는다(문서 점검은 커밋 안 된 변경을 버리고 시작한다). 아니면 `agentflow:reviewer`를 `review` 모델·effort로 맡긴다: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/models.py candidates <프로젝트> review --claude`의 첫 줄(서브에이전트로 띄우므로 claude 후보만. 없으면 멈추고 묻는다, effort `기본`이면 넘기지 않는다). 지시문은 1줄 `agentflow: 문서 점검`, 2줄 `작업 폴더: work/<단계>`, 3줄 `스킬: agentflow:docs-check`, 4줄 `기본 브랜치: <기본 브랜치>`. 한 줄의 앞머리 `문서: … — <경로>`만 읽는다. 이 꼴이 아니면 한 번만 다시 보내 달라고 하고(SendMessage), 그래도 아니면 멈추고 사람에게 묻는다. 맡겼든 건너뛰었든 결과 파일 둘째 줄의 `볼 것`이 1 이상이면, 그 파일의 "사람이 볼 것"을 보여 주고 이대로 보관하고 합칠지 묻는다. 답을 받기 전에는 진행하지 않는다.
4. 교훈 정리를 맡긴다. `work/<단계>/lessons.md`가 커밋돼 있으면 정리는 끝났으니 건너뛴다(끊긴 close를 다시 부른 것). `git status --porcelain docs/LESSONS.md docs/DECISIONS.md`에 변경이 있는데 `work/<단계>/lessons.md`가 작업 트리에 없으면 사람이 직접 고친 것일 수 있다(교훈 정리는 `docs/`를 고치기 전에 그 파일부터 쓴다). 3번처럼 맡기지 않고 멈춰 묻는다. 아니면 3번과 같은 모델·effort로 `agentflow:reviewer`에게 맡긴다. 지시문은 1줄 `agentflow: 교훈 정리`, 2줄 `작업 폴더: work/<단계>`, 3줄 `스킬: agentflow:lessons`. 한 줄의 앞머리 `교훈: … — <경로>`만 읽고, 이 꼴이 아니면 3번처럼 한 번만 다시 묻는다.
5. 복사 전에 `git add work/<단계>`로 올리고 단계 브랜치에 커밋한다(`git rm -r`이 모두 지우도록).
6. `work/<단계>/`를 보관소의 `<단계>/`로 복사한다. 두 쪽의 파일 수가 같은지 확인한다. 다르면 멈춘다.
7. 복사본의 `.md` 파일마다 맨 위에 한 줄을 붙인다: `> 기록 시점: <날짜>. 지금 기준은 프로젝트의 docs/DECISIONS.md를 본다.`
8. 보관소의 `<단계>/INDEX.md`를 쓴다. 작업마다 한 줄: ``- `<작업>/` — <review.md의 결과 줄 또는 리뷰 없음>``
9. 보관소의 `INDEX.md`에 한 줄을 덧붙인다: ``- `<단계>/` (<날짜>) — <PLAN.md의 목표 줄>``
10. 보관소 저장소에 커밋한다.
11. 6번에서 파일 수를 확인한 뒤에만 프로젝트에서 `git rm -r work/<단계>`를 하고 단계 브랜치에 커밋한다. 뒤에 `git status --porcelain work/<단계>`가 비어 있어야 한다. 남아 있으면 멈추고 알린다. 무시된 파일은 `git rm`이 지우지 않으므로 `rm -f work/<단계>/*/result` 뒤 `find work/<단계> -depth -type d -empty -exec rmdir {} \;`로 빈 폴더를 지운다(보관소에는 6번 복사로 이미 있다). 그다음 `work/`가 없으면(마지막 단계를 지워 비었다) `mkdir -p work`로 다시 만든다(다음 단계의 plan·run이 쓰는 폴더다).
12. 합친다(`git merge --no-ff`). 이 스킬 폴더의 `merge.md` "합치기"대로 한다. `<브랜치>`는 `af/<단계>`, `<합치기 메시지>`는 `<단계>: 단계 합치기 — <PLAN.md의 목표 줄>`이다(목표 줄은 보관소 `INDEX.md`의 그 단계 줄에서 읽는다).
13. push한다(`git push`). `merge.md` "push"대로 기본 브랜치를 보낸다. 보관소도 `git -C <보관소> remote`가 비어 있지 않으면 같은 규칙으로 보관소의 현재 브랜치를 push한다. 거절되면 `--force`로 밀지 않고 멈춰 거절 메시지를 알린다.
14. 이 단계에서 띄운 하위 세션을 정리한다. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sessions.py" list --project <프로젝트 절대 경로> --stage <단계> --tag agentflow`가 아무것도 찍지 않으면 넘어간다. 찍었으면 그 줄을 모두(번호·하네스·날짜·제목) 보이고 묻는다: "이 단계에서 띄운 세션 N개입니다. 모두 지울까요? 남길 번호가 있으면 적어 주세요." 답이 오기 전에는 지우지 않는다. 모두 지우기면 같은 거르기로 `clean`, 몇 개를 남기면 `clean … --keep <번호,…>`, 모두 남기면 `clean … --forget`(지우지 않고 장부에서만 뺀다). `실패:` 줄이 나와도 멈추지 않고 15번 알림에 넣는다. worker가 장부에 적지 못한 세션은 `grep -rh --include=handoff.md '^- 장부에 없는 세션:' <보관소>/<단계>`로 찾아 장부 줄이 없어도 15번 알림에 그대로 넣는다(지우는 것은 사람이 정한다). `test` 태그 줄은 여기서 묻지 않는다(사람이 "테스트 세션 정리"를 부탁할 때 정리한다).
15. 끝에 사람에게 한 줄씩 알린다: 문서 점검 한 줄, 보관 위치, 합친 커밋(`git rev-parse --short HEAD`), push한 곳(또는 건너뛴 것), 지운 세션 수와 실패한 것.

## 하지 않는 것
보관소에 이미 있는 단계 덮어쓰기, 파일 수 확인 전 삭제, 교훈·문서를 직접 판단해 쓰기(lessons·docs-check가 한다), `--force` push, 충돌 풀기, 단계 브랜치 지우기·push.
