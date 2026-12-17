# Herdr로 하위 띄우기
> 읽는 때: `HC_TERMINAL_ID`가 있고 사람이 하위를 Herdr로 띄우길 원할 때, 또는 맡길 worker 모델이 `codex`이거나 리뷰 모델이 `agy:`일 때(`pick.md`)

하위를 별도 터미널로 띄워 사람이 옆에서 보고 끼어들 수 있게 한다. 결과는 하위가 작업 폴더의 결과 파일(`<작업 폴더>/result`)에 쓰고 run이 읽는다. 하네스와 상관없이 "파일을 쓰고 멈추기"만 하면 되므로 하위에게 `hc send`로 보고시키지 않는다. 그 밖의 절차(시도 번호, 파일 옮기기, 질문·되돌리기 갈래)는 `SKILL.md` 그대로다.

## 권한
하위를 띄울 때마다(새 worker·reviewer, 되돌리기 새 worker) 먼저 권한 파일을 그 하위의 하네스 설정으로 만든다. `<플러그인>`은 이 스킬 폴더(`skills/run/`)의 두 단계 위 폴더의 절대 경로다.
```
python3 <플러그인>/scripts/permissions.py build <프로젝트> <worker|reviewer> <claude|agy|codex> --brief <작업 폴더>/brief.md
```
- 역할은 worker면 `worker`, review·diagnose면 `reviewer`다. 프로젝트의 `.agentflow/permissions/`(`common.json`, 역할 파일)와 브리프 `## 필요한 명령`·`## 필요한 접속`을 합친다. 권한 파일이 없으면 플러그인 템플릿에서 먼저 만든다.
- 찍힌 한 줄이 그 하위의 권한이다. Claude·agy는 `--settings`에 넘길 파일, codex는 `CODEX_HOME`으로 넘길 폴더다.
- `권한 오류: …`로 끝나면(브리프가 deny를 풀려 함, 하네스가 표현하지 못하는 규칙, 형식 오류) 띄우지 않고 멈춰 그 줄을 사람에게 보인다. 권한 파일은 사람이 고친다. run도 하위도 고치지 않는다.
- 서브에이전트로 맡길 때는 쓰지 않는다(서브에이전트는 run 세션의 권한을 쓴다).

## 띄우기
하위의 hc 이름(`<이름>`)은 작업 폴더 `work/<단계>/<작업>`의 `<단계>-<작업>`을 소문자로 쓴다(예: `p1-t1`, fix의 `work/fix/F1`은 `fix-f1`). hc 이름은 a-z 0-9 - _ . 만 되고, `t1`처럼 터미널 주소 모양인 이름은 거절한다(2026-12-17). reviewer는 끝에 `-rv`를 붙인다. 지시를 모두 첫 프롬프트에 넣는다(`hc send`로 보낸 글은 슬래시 명령이 되지 않는다). codex worker는 `codex.md`의 명령으로 띄우고 받기·끝내기는 이 파일대로 한다.
```
python3 <플러그인>/scripts/sessions.py mark claude
rm -f <작업 폴더>/result
hc run --bg --name <이름> --cwd <프로젝트> claude --session-id <uuid> --model <모델> [--effort <e>] --permission-mode auto --settings <권한 파일> "/agentflow:work <작업 폴더>
<표시 줄>
작업 폴더: <경로>
[되돌리기: <review.md 경로>]
결과 파일: <작업 폴더>/result"
hc wait --children any
```
- 하위는 스킬의 "결과 파일 (Herdr)"대로 턴마다 마지막 한 줄을 글자 그대로, 덧붙이는 말 없이 결과 파일에 쓴다.
- 하위는 run의 자식이라 run 세션이 끝나면 함께 끝난다(`--outlive-parent`는 쓰지 않는다). 그래서 다시 시작할 때 옛 하위가 남아 같은 파일을 만지지 않는다.
- 하위는 늘 `--permission-mode auto`로 띄운다. run은 권한을 대신 승인하지 않으므로 기본 모드면 하위가 권한 질문마다 멈춘다. `--settings`의 allow는 묻지 않고 실행되고 deny는 거부된다. 그 밖은 auto가 판단한다.
- `[되돌리기: …]` 줄은 되돌리기 새 worker일 때만 넣는다. 표시 줄은 하위가 무시하지만 이 줄과 `결과 파일:` 줄은 따른다.
- reviewer도 같은 형식이다. 첫 줄은 `/agentflow:review <작업 폴더>` 또는 `/agentflow:diagnose <작업 폴더>`, `--model`·`--effort`는 review면 `pick.md`로 고른 후보, diagnose면 `models.json`의 `diagnose` 값. 첫 줄 뒤의 줄은 `$ARGUMENTS`에 함께 들어간다.
- `질문`: `hc send <worker 주소> "<questions.md 경로>에 사실만 답하고 다시 한 줄 보고" --wait`, 받은 뒤 `hc send <reviewer 주소> "<questions.md 경로>에 답이 있다. 이어서 리뷰하라" --wait`로 이어 가게 한다. `반려(되돌리기)`도 같은 worker에게 `hc send … --wait`로 맡기고, 받은 뒤 새 reviewer로 5번을 다시 한다.
- 처음 쓰는 폴더는 신뢰 창이 뜬다. 사람이 넘긴다.
- `mark`가 찍은 `<찍은 파일>\t<uuid>`의 uuid를 `--session-id`로 넘긴다. 아래 "세션 기록"을 본다.

## 세션 기록
하위를 띄울 때마다(새 worker·reviewer, 되돌리기 새 worker, codex worker, agy reviewer) 그 세션을 장부에 적는다. 정리는 close(그 단계)와 fix의 알려진 문제 입구가 사람에게 묻고 한다.
- 띄우기 바로 전: `python3 <플러그인>/scripts/sessions.py mark <claude|codex|agy>`(codex는 `--home <codex 홈>`을 붙인다). 찍힌 첫 칸이 `<찍은 파일>`이다.
- 그 하위의 첫 결과를 받은 뒤, 끝내기(`hc kill`) 전: `python3 <플러그인>/scripts/sessions.py record <찍은 파일> --project <프로젝트> --stage <단계> --name <이름>`. `<단계>`는 작업 폴더 `work/<단계>/…`의 둘째 마디다(fix의 `work/fix/F1`은 `fix`).
- 같은 하위에게 `hc send`로 다시 보내는 것은 새 세션이 아니므로 적지 않는다.
- `mark`·`record`가 실패해도 멈추지 않는다. 그 줄을 끝 요약에 넣는다.

## 결과 받기
하위에게 일을 보낼 때마다(띄우기, 질문, 되돌리기, 질문 뒤 재리뷰) 이 순서를 지킨다. worker와 reviewer는 같은 작업 폴더의 결과 파일을 쓰지만 한 번에 하나만 일한다.
1. 보내기 전에 `rm -f <작업 폴더>/result`로 앞 턴의 결과를 지운다.
2. 보낸다. 띄운 하위는 `hc wait --children any`로, 이미 있는 하위에게 다시 보낼 때는 `hc send <주소> "<글>" --wait`로 그 턴이 끝날 때까지 기다린다. 기다림은 일정 시간(기본 180초)마다 하위가 아직 일하는 중이어도 돌아온다. 그때는 `hc wait <주소>`로 이어 기다리고, 시간이 다 된 `hc send … --wait`는 다시 보내지 않는다(같은 지시가 두 번 들어간다).
3. 그 하위가 멈췄으면 `<작업 폴더>/result`를 읽는다. 앞머리 판단은 `SKILL.md` "한 줄 읽기"대로다.
4. 읽은 뒤 `rm -f <작업 폴더>/result`로 지운다(커밋하지 않는다).

멈췄는데 결과 파일이 없으면:
- 다른 하위의 소식이면 다시 기다린다.
- `hc get <주소> --json`의 상태가 `working`이면(기다림이 시간 되어 돌아온 것) 아무것도 보내지 않고 `hc wait <주소>`로 다시 기다린다.
- `hc get <주소> --json`의 `turn`이 0이면 아직 시작 중이다. 다시 기다린다. 상태가 `blocked`(권한·신뢰 창)이면 사람에게 넘긴다.
- 아니면 `hc send <주소> "마지막 한 줄을 <작업 폴더>/result에 형식대로 써라" --wait`를 한 번만 보낸다. 형식이 틀린 한 줄을 다시 쓰게 할 때도 같다.
- 그래도 없고 worker면 작업 폴더 파일로 정한다: `report.md`가 있으면 `보고함`, `handoff.md` 둘째 줄이 `상태: 완료`이면 `완료`.
- 그 밖이면 `hc read <주소>`로 화면을 보여 주며 사람에게 묻는다(권한 창, 오류, 알 수 없는 멈춤 모두).

## 끝내기
끝내기는 run만 한다. 하위가 스스로 `hc kill` 하지 않는다. 한 줄을 받을 때마다 아래대로 `hc kill <주소>` 한다.
- reviewer를 살려 두는 것은 `질문`뿐이다. `결과: 질문`은 reviewer의 마지막 한 줄이 아니다. `통과`·`반려`·`반려(되돌리기)`·`진단…`을 받으면 그 reviewer를 끝낸다(`review.md`는 이미 다 썼다).
- worker는 리뷰 결과가 나올 때까지 살려 둔다. `완료`는 worker를 끝내는 때가 아니다(리뷰가 `질문`·`반려(되돌리기)`를 내면 그 worker에게 맡긴다). 리뷰 `통과`, `반려`, 두 번째 `반려(되돌리기)`(6번으로 간다)를 받거나 worker가 `보고함`을 보내면 그 worker를 끝낸다.
