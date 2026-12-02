# codex worker 맡기기
> 읽는 때: run이 맡길 브리프의 `모델:` 줄이 `codex`일 때

worker를 Claude 대신 OpenAI Codex CLI로 돌린다. 그 밖의 절차(시도 번호, 파일 옮기기, 질문·되돌리기, 끝내기)는 `SKILL.md` 그대로다.

## 조건
- Herdr로만 띄운다. `HC_TERMINAL_ID`가 없으면 맡기지 않고 멈춰 사람에게 묻는다. Sonnet으로 몰래 바꾸지 않는다.
- 처음 쓰는 폴더는 codex 신뢰 창이 뜬다. 사람이 넘긴다.
- 샌드박스 없이 돈다(`-s danger-full-access -a never`). 명령마다 묻지 않고 막는 것도 없다(Claude worker의 auto 모드 판별도 없다). 그래서 커밋은 codex worker가 Claude worker처럼 직접 한다. 결과 한 줄은 notify가 보낸다(아래).

## 띄우기
- `<플러그인>`: 이 스킬 폴더(`skills/run/`)의 두 단계 위 폴더의 절대 경로. codex는 변수를 풀지 못하므로 실제 경로를 글자로 넣는다.
- `<codex 모델>`: `.agentflow/models.json`(없으면 `<플러그인>/models.json`)의 `codex.model`.
- effort는 브리프 `effort:` 값이다. `기본`이면 `-c 'model_reasoning_effort=…'`를 뺀다. 확인된 값은 `low`·`medium`·`high`.
- `<이름>`: 작업 ID를 소문자로(hc 이름은 a-z 0-9 - _ .).
```
hc run --bg --name <이름> --cwd <프로젝트> codex -m <codex 모델> -c 'model_reasoning_effort="<effort>"' -s danger-full-access -a never -c 'notify=["python3","-I","<플러그인>/scripts/codex_notify.py","<run의 $HC_TERMINAL_ID 값>"]' "<표시 줄>
작업 폴더: <경로>
[되돌리기: <review.md 경로>]
먼저 <플러그인>/skills/work/codex.md 를 읽고 그대로 따라라."
hc wait --children any
```
- 표시 줄은 `SKILL.md` 형식 그대로이고 `tier=codex/<effort|기본>`이다.
- 띄운 뒤 `hc get <이름> --json`의 `argv`에 `<플러그인>` 자리가 실제 경로로 들어갔는지 한 번 본다.

## 한 줄 받기
- 턴이 끝나면 codex가 `codex_notify.py`를 불러 마지막 답의 마지막 줄을 `hc send`로 보낸다. 받는 글은 `<hc from="…">상태: …</hc>`이고 `SKILL.md` "한 줄 읽기"대로 읽는다. 다시 보내 달라고 할 때는 `hc send <이름> "마지막 한 줄을 형식대로 다시 써라"`.
- `hc wait`가 그 codex의 멈춤만 알리고 한 줄이 오지 않았으면:
  - 그 터미널 `turn`이 0이면 아직 시작 중이다. 다시 기다린다.
  - 아니면 작업 폴더 파일로 정한다: `report.md`가 있으면 `보고함`, `handoff.md` 둘째 줄이 `상태: 완료`이면 `완료`. 둘 다 없으면 `hc read <이름>`으로 화면을 보고, 권한·오류로 멈췄으면 사람에게 묻는다.
