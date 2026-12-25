"""사용자 단계 폴더($AGENTFLOW_HOME, 기본 ~/.agentflow)를 찾는 한 곳.

agy의 샌드박스는 이 폴더를 없는 것처럼 보여 준다. 그대로 두면 사람이 정한 설정 대신 기본값이 오류 없이
쓰이므로, 그때는 Hidden으로 멈춘다. 각 스크립트의 main이 자기 오류 모양으로 찍는다. 폴더는 보여도 그 안의
것이 다른 곳(예: dotfiles 폴더)으로 가는 링크면 그것만 안 보일 수 있다. 그래서 사용자 단계의 것을 볼 때는
visible을, 설정 파일을 읽을 때는 read_setting을 거친다.
"""
import os
from pathlib import Path


class Hidden(Exception):
    pass


def user_home() -> Path:
    """절대 경로. 심볼릭 링크는 풀지 않고 `..`도 접지 않는다(링크 뒤의 `..`은 뜻이 달라진다)."""
    path = Path(os.environ.get("AGENTFLOW_HOME") or Path.home() / ".agentflow").absolute()
    if os.environ.get("ANTIGRAVITY_AGENT") and not os.path.isdir(path):
        # 샌드박스는 홈을 읽기 전용으로 보여 준다. 쓸 수 있으면 밖이고, 폴더가 정말 없는 것이다
        above = next(p for p in path.parents if os.path.isdir(p))
        if not os.access(above, os.W_OK):
            raise Hidden(_advice(path))
    return path


def _advice(path, link=None) -> str:
    text = (f"this shell runs in a sandbox that hides {path}{f' (where {link} links to)' if link else ''}, so your "
            "user-level settings cannot be read. Run the same command again outside the sandbox. To make them "
            f'readable for good, the person can add "read_file({path})" to permissions.allow in their agy '
            "settings.json.")
    return text + (" If this comes up outside the sandbox too, the link is broken." if link else "")


def visible(path: Path) -> Path:
    """사용자 단계의 path를 그대로 돌려준다. agy의 셸에서 대상이 안 보이는 링크면 Hidden이다."""
    if os.environ.get("ANTIGRAVITY_AGENT") and os.path.islink(path) and not os.path.exists(path):
        raise Hidden(_advice(os.path.realpath(path), path))
    return path


def read_setting(path: Path):
    """설정 파일의 글. 정말 없으면 None이고, 있는데 읽지 못하면(끊긴 링크도) OSError다: 없는 것으로 보면
    기본값이 조용히 쓰인다."""
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, NotADirectoryError):
        if os.path.islink(path):
            raise
        return None
