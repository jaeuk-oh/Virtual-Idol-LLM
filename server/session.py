"""
세션 관리 모듈
session_id별로 MemoryManager 인스턴스를 인메모리로 관리.
"""

from server.memory import MemoryManager

_sessions: dict[str, MemoryManager] = {}


def get_or_create(session_id: str) -> MemoryManager:
    """session_id에 해당하는 MemoryManager 반환. 없으면 새로 생성."""
    if session_id not in _sessions:
        _sessions[session_id] = MemoryManager()
    return _sessions[session_id]
