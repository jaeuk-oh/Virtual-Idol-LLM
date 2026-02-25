"""
Context Window 관리 및 LLM 요약 모듈

대화가 길어질 때 오래된 메세지를 LLM으로 요약하여 압축.
system prompt는 항상 보존.
"""

from server import inference, persona

MAX_CONTEXT_TOKENS = 700  # 1024 max_seq_length 중 700 이상이면 압축
KEEP_LAST_N = 4           # 최근 4개 메세지(2 교환)는 항상 보존


class MemoryManager:
    """세션별 대화 기록 관리.

    사용 순서:
        memory.add_user(text)
        messages = memory.get_messages()  # 자동 압축 포함
        for token in inference.stream(messages): ...
        memory.add_assistant(response)
    """

    def __init__(self):
        self.history: list[dict] = []  # system prompt 제외한 대화 기록

    def add_user(self, content: str) -> None:
        self.history.append({"role": "user", "content": content})

    def add_assistant(self, content: str) -> None:
        self.history.append({"role": "assistant", "content": content})

    def get_messages(self) -> list[dict]:
        """system prompt + history 반환. 필요 시 자동 압축."""
        messages = persona.build_messages(self.history)
        if inference.count_tokens(messages) > MAX_CONTEXT_TOKENS:
            print("[메모리 압축] 컨텍스트 한계 도달 — 이전 대화 요약 중...")
            self._compress()
        return persona.build_messages(self.history)

    def _compress(self) -> None:
        """오래된 대화를 LLM으로 요약 후 history 압축."""
        if len(self.history) <= KEEP_LAST_N:
            return

        body = self.history[:-KEEP_LAST_N]
        recent = self.history[-KEEP_LAST_N:]

        body_text = "\n".join(
            f"{msg['role'].upper()}: {msg['content']}" for msg in body
        )
        summary_messages = [
            {
                "role": "user",
                "content": (
                    "다음 대화 내용을 한국어로 3문장 이내로 간결하게 요약해줘. "
                    "요약문만 출력하고 다른 말은 하지 마:\n\n" + body_text
                ),
            }
        ]

        summary = inference.generate(summary_messages, max_tokens=150)

        if summary.strip():
            self.history = [
                {"role": "user", "content": "[이전 대화 요약]"},
                {"role": "assistant", "content": summary.strip()},
            ] + recent
            print("[메모리 압축] 완료")
        else:
            self.history = recent
            print("[메모리 압축] 요약 실패 — 최근 대화만 유지")
