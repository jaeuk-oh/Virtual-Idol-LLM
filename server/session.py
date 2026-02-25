"""
세션 관리 모듈
Supabase messages 테이블에 대화 기록을 영구 저장.
서버 재시작 후에도 session_id로 이전 대화 복원 가능.
"""

import os

from dotenv import load_dotenv
from supabase import create_client

from server.memory import MemoryManager

load_dotenv()
_client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_ANON_KEY"])
_sessions: dict[str, "Session"] = {}


class Session:
    """session_id별 대화 관리 — MemoryManager(인메모리) + Supabase(영구 저장) 연동."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.memory = MemoryManager()
        self._load()

    def add_user(self, content: str) -> None:
        self.memory.add_user(content)
        self._save("user", content)

    def add_assistant(self, content: str) -> None:
        self.memory.add_assistant(content)
        self._save("assistant", content)

    def get_messages(self) -> list[dict]:
        return self.memory.get_messages()

    def _load(self) -> None:
        """Supabase에서 기존 대화 기록 로드."""
        try:
            rows = (
                _client.table("messages")
                .select("role, content")
                .eq("session_id", self.session_id)
                .order("created_at")
                .execute()
                .data
            )
            for row in rows:
                if row["role"] == "user":
                    self.memory.add_user(row["content"])
                else:
                    self.memory.add_assistant(row["content"])
            if rows:
                print(f"[Supabase] 세션 복원 완료: {len(rows)}개 메세지")
        except Exception as e:
            print(f"[Supabase] 로드 실패 (인메모리로 진행): {e}")

    def _save(self, role: str, content: str) -> None:
        """Supabase에 메세지 저장."""
        try:
            _client.table("messages").insert({
                "session_id": self.session_id,
                "role": role,
                "content": content,
            }).execute()
        except Exception as e:
            print(f"[Supabase] 저장 실패: {e}")


def get_or_create(session_id: str) -> Session:
    """session_id에 해당하는 Session 반환. 없으면 새로 생성 (Supabase에서 복원 시도)."""
    if session_id not in _sessions:
        _sessions[session_id] = Session(session_id)
    return _sessions[session_id]
