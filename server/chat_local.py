"""
로컬 채팅 테스트 스크립트
Bang Chan 페르소나로 MLX 모델과 대화하는 CLI 인터페이스
"""

import sys
import time

from server import inference, persona
from server.memory import MemoryManager


def print_separator():
    print("\n" + "─" * 50 + "\n")


def main():
    print("=" * 50)
    print("  Bang Chan 페르소나 채팅 테스트")
    print("  종료: 'q' 또는 'quit' 입력")
    print("=" * 50)

    print()
    t0 = time.time()
    inference.get_engine()
    load_time = time.time() - t0
    print(f"  로딩 시간: {load_time:.1f}초\n")

    print(f"✅ 페르소나 로딩 완료 (Bang Chan)\n")
    print_separator()

    memory = MemoryManager()

    while True:
        try:
            user_input = input("나: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n채팅을 종료합니다.")
            break

        if not user_input:
            continue
        if user_input.lower() in ("q", "quit", "exit"):
            print("\n채팅을 종료합니다.")
            break

        memory.add_user(user_input)
        messages = memory.get_messages()

        print("\n방찬: ", end="", flush=True)
        t_start = time.time()
        response_tokens = []

        for token in inference.stream(messages):
            print(token, end="", flush=True)
            response_tokens.append(token)

        elapsed = time.time() - t_start
        full_response = "".join(response_tokens)
        memory.add_assistant(full_response)

        _, tokenizer = inference.get_engine()
        token_count = len(tokenizer.encode(full_response))
        print(f"\n\n  [{token_count}토큰 / {elapsed:.1f}초 / {token_count/elapsed:.1f} tok/s]")
        print_separator()


if __name__ == "__main__":
    # 프로젝트 루트에서 실행: uv run python server/chat_local.py
    main()
