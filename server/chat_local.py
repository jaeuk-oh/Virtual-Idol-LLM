"""
로컬 채팅 테스트 스크립트
Bang Chan 페르소나로 MLX 모델과 대화하는 CLI 인터페이스
"""

import sys
import time
from pathlib import Path

# 프로젝트 루트 기준 경로
ROOT = Path(__file__).parent.parent
MODEL_PATH = str(ROOT / "models" / "qwen2.5-7b-instruct-4bit")
ADAPTER_PATH = str(ROOT / "training" / "adapters")
SYSTEM_PROMPT_PATH = ROOT / "persona" / "system_prompt.txt"


def load_system_prompt() -> str:
    with open(SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read().strip()


def print_separator():
    print("\n" + "─" * 50 + "\n")


def main():
    print("=" * 50)
    print("  Bang Chan 페르소나 채팅 테스트")
    print("  종료: 'q' 또는 'quit' 입력")
    print("=" * 50)

    # 모델 로딩
    print("\n모델 로딩 중... (최초 1회, 약 10~20초 소요)")
    t0 = time.time()

    from mlx_lm import load, stream_generate

    model, tokenizer = load(MODEL_PATH, adapter_path=ADAPTER_PATH)
    load_time = time.time() - t0
    print(f"✅ 모델 로딩 완료 ({load_time:.1f}초)\n")

    # 시스템 프롬프트 로딩
    system_prompt = load_system_prompt()
    print("✅ 페르소나 로딩 완료 (Bang Chan)\n")
    print_separator()

    # 대화 기록 (멀티턴 유지)
    messages = [{"role": "system", "content": system_prompt}]

    while True:
        # 사용자 입력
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

        # 대화 기록에 추가
        messages.append({"role": "user", "content": user_input})

        # 프롬프트 생성
        prompt = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

        # 스트리밍 응답 출력
        print("\n방찬: ", end="", flush=True)
        t_start = time.time()
        response_tokens = []

        for response in stream_generate(
            model,
            tokenizer,
            prompt=prompt,
            max_tokens=512,
        ):
            print(response.text, end="", flush=True)
            response_tokens.append(response.text)

        elapsed = time.time() - t_start
        full_response = "".join(response_tokens)

        # 속도 정보 출력
        token_count = len(tokenizer.encode(full_response))
        print(f"\n\n  [{token_count}토큰 / {elapsed:.1f}초 / {token_count/elapsed:.1f} tok/s]")
        print_separator()

        # 대화 기록에 응답 추가
        messages.append({"role": "assistant", "content": full_response})


if __name__ == "__main__":
    main()
