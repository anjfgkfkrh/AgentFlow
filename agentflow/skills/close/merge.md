# 기본 브랜치에 합치기·push
> 읽는 때: close 13·14번, fix 알려진 문제 입구의 끝에서

읽는 쪽이 두 값을 채운다: `<브랜치>`(합칠 브랜치), `<합치기 메시지>`. `<기본 브랜치>`는 읽는 쪽이 이미 정해 두었다(close 머리의 "기본 브랜치와 다시 부르기"와 같은 규칙). "작업 트리가 깨끗하다"는 `git status --porcelain --untracked-files=no`가 비어 있다는 뜻이다.

## 합치기
작업 트리가 깨끗할 때 `git switch <기본 브랜치>`를 한다(깨끗하지 않으면 멈추고 묻는다). 기본 브랜치에 upstream이 있으면(`git rev-parse --abbrev-ref <기본 브랜치>@{u}`가 성공하면) `git pull --ff-only`를 하고, 실패하면 멈추고 알린다. upstream이 없으면 pull 없이 합친다. 그다음 `git merge --no-ff <브랜치> -m "<합치기 메시지>"`를 한다. 충돌하면 `git merge --abort`로 되돌리고 `git switch <브랜치>` 한 뒤, 충돌한 파일을 말하고 멈춘다. 충돌은 사람이 푼다. 끝나면 `work/`가 없을 때 `mkdir -p work`를 한다(다음 단계의 plan·run이 쓰는 폴더다).

## push
`git remote`가 비어 있으면 건너뛰고 "원격이 없어 push 건너뜀"이라고 알린다. 원격이 하나면 그 원격에, 여럿이면 기본 브랜치의 upstream 원격에 `git push <원격> <기본 브랜치>`로 기본 브랜치만 보낸다(upstream이 없고 원격이 여럿이면 묻는다). 거절되면 `--force`로 밀지 않고 멈춰 거절 메시지를 알린다. `<브랜치>`는 push하지 않고 지우지도 않는다.
