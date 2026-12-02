# A-3: 로그인 토큰 만료 처리
모델: Sonnet / effort: medium | 선행: A-2 통과

## 목표
토큰이 만료되면 재발급을 한 번 시도하고, 실패하면 로그인 화면으로 보낸다.

## 완료 조건
- `test_token_refresh_once`, `test_expired_redirects_to_login` 통과
- 프로젝트 검사 명령(checks) 전체 통과

## 수정 가능 범위
- `src/auth/`
- `tests/test_auth.py`

## 삭제할 파일
- `src/auth/legacy_token.py`

## 볼 위치
- `src/auth/session.py`의 `refresh_token`
- `docs/SPEC.md`의 "로그인" 장

## 미리 정한 판단
- 재발급은 한 번만 시도한다.
  이유: 무한 재시도는 서버 부하와 화면 멈춤을 만든다. 버린 대안: 지수 백오프 반복

## 체크포인트 (각각 검사 통과 후 커밋)
1. `src/auth/session.py` 재발급 한 번 시도 → `test_token_refresh_once` 통과
2. 실패 시 로그인 화면 이동, `legacy_token.py` 삭제 → `test_expired_redirects_to_login` 통과

## 제약
- 기존 테스트의 기대값은 바꾸지 않는다.

## 알려진 함정
- 이전 시도에서 `refresh_token`이 만료 직후 두 번 호출되어 중복 요청이 났다.

## 상위로 올릴 조건
기본 규칙(범위 밖·기대값 변경·두 번 고쳐도 남는 오류는 보고) + 로그인 화면 동작을 바꿔야 하는 경우
