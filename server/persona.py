"""
System Prompt 관리 및 Persona Alignment 모듈
모듈 임포트 시 system_prompt.txt를 1회 로딩
"""

from pathlib import Path

ROOT = Path(__file__).parent.parent
_SYSTEM_PROMPT_PATH = ROOT / "persona" / "system_prompt.txt"


def _load_system_prompt() -> str:
    with open(_SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read().strip()


SYSTEM_PROMPT: str = _load_system_prompt()


def build_messages(history: list[dict]) -> list[dict]:
    """history 앞에 system prompt를 항상 붙여서 반환.

    Args:
        history: system prompt를 제외한 대화 기록
                 [{"role": "user", "content": "..."}, ...]

    Returns:
        system prompt가 첫 번째로 포함된 전체 메세지 리스트
    """
    return [{"role": "system", "content": SYSTEM_PROMPT}] + history
