# agy reviewer 맡기기
> 읽는 때: run이 `pick.md`로 고른 리뷰 모델이 `agy:`로 시작할 때

작업 리뷰(`agentflow:review`)를 Claude Code 대신 Antigravity CLI(`agy`)의 모델로 돌린다. 진단(`agentflow:diagnose`)은 `diagnose` 값대로 지금처럼 맡긴다. 그 밖의 절차(시도 번호, 파일 옮기기, 질문·되돌리기 갈래)는 `SKILL.md` 그대로다.

## 조건
- Herdr로만 띄운다. `HC_TERMINAL_ID`가 없으면 맡기지 않고 멈춰 사람에게 묻는다. Claude reviewer로 몰래 바꾸지 않는다.
- agy는 `CLAUDE.md`를 읽지 않고 `AGENTS.md`를 읽는다. agy reviewer를 처음 띄우기 전에 `codex.md`의 "AGENTS.md 확인"을 그대로 한다(이 세션에서 codex와 합쳐 한 번).
- 권한은 `--mode auto`(작업 폴더 안 쓰기와 안전한 명령은 묻지 않고, 위험한 명령은 멈춘다)에 이 세션에만 쓰는 규칙(`--settings`, 저장되지 않는다)을 더한다. 규칙 파일은 `herdr.md` "권한"을 `reviewer agy`로 돌려 만든다(권한 파일의 allow·deny, 읽기 deny는 `read_file`, 쓰기 deny는 `write_file`). `ask`는 두지 않는다(Deny > Ask > Allow라서 넓은 `ask`가 `allow`를 덮는다).
- 처음 쓰는 폴더는 agy 신뢰 창이 뜰 수 있다. 사람이 넘긴다.

## 띄우기
- `<플러그인>`: 이 스킬 폴더(`skills/run/`)의 두 단계 위 폴더의 절대 경로. agy는 변수를 풀지 못하므로 실제 경로를 글자로 넣는다.
- `<agy 모델>`: 고른 모델에서 `agy:`를 뗀 값(예: `claude-opus-5-5-medium`, 목록은 `agy models`). effort는 모델 이름에 들어 있으므로 `--effort`는 넘기지 않는다.
- 표시 줄은 `SKILL.md` 형식 그대로이고 `tier=agy:<agy 모델>/기본`이다.
- `<권한 파일>`: `herdr.md` "권한"을 `reviewer agy`로 돌려 찍힌 파일.
- `<이름>`: `herdr.md` "띄우기"의 reviewer 이름(`<단계>-<작업>-rv` 소문자).
```
python3 <플러그인>/scripts/sessions.py mark agy
rm -f <작업 폴더>/result
hc run --bg --name <이름> --cwd <프로젝트> agy --model <agy 모델> --mode auto --settings <권한 파일> -i "<표시 줄>
작업 폴더: <경로>
스킬: agentflow:review
결과 파일: <작업 폴더>/result
프로젝트: <프로젝트 절대 경로>
먼저 <플러그인>/skills/review/agy.md 를 읽고 그대로 따라라."
hc wait --children any
```
- 세션 기록(`mark` 뒤 첫 결과를 받고 `record`)은 `herdr.md` "세션 기록"대로 한다.
- `프로젝트:` 줄을 꼭 넣는다. 없으면 agy 모델이 스킬 파일이 있는 플러그인 저장소를 프로젝트로 알고 그리로 `cd`한다.
- `-i`로 띄워야 첫 프롬프트 뒤에도 세션이 살아 있어 `질문` 뒤 `hc send … --wait`로 이어 갈 수 있다(`-p`는 한 턴 뒤 끝난다).
- 띄운 뒤 `hc get <이름> --json`의 `argv`에 `<플러그인>` 자리가 실제 경로로 들어갔는지 한 번 본다.

## 받기와 끝내기
`herdr.md`의 "결과 받기"·"끝내기"대로 하되 기다리는 법만 다르다. Herdr는 agy가 일하는 동안에도 `idle`·`turn 0`으로 볼 때가 있어 `hc wait`가 곧바로 돌아온다. 그래서 결과 파일로 기다린다.
- 보낸 뒤(띄우기, `hc send`는 `--wait` 없이) Bash 백그라운드로 `for i in $(seq 1 3600); do [ -s <작업 폴더>/result ] && break; sleep 1; done`를 돌리고, 끝나면 결과 파일을 읽는다. reviewer는 그 턴의 커밋을 마친 뒤 결과 파일을 쓰므로 파일이 생기면 턴이 끝난 것이다.
- 한 시간이 지나도 없으면 `hc read <이름>`으로 화면을 보여 주며 사람에게 묻는다. `herdr.md`의 `turn` 0·`working` 갈래는 agy에 쓰지 않는다.
- `질문`: worker의 답을 받은 뒤 같은 reviewer에게 `hc send <이름> "<questions.md 경로>에 답이 있다. 이어서 리뷰하라"`를 보내고 위처럼 기다린다.
- 이어 가지 못하면(세션이 끝났거나 보낸 글을 받지 않으면) 그 reviewer를 끝내고 같은 방식으로 새 agy reviewer를 띄운다. 스킬은 `questions.md`에 답이 있으면 다시 묻지 않고 그 답으로 판단한다.

## 사용량
`agy usage`로 본다.
