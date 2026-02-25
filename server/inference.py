"""
MLX 모델 로딩 및 추론 모듈
모듈 레벨 싱글톤으로 관리 — 최초 호출 시 1회만 로딩
"""

import threading
from pathlib import Path
from typing import Generator

ROOT = Path(__file__).parent.parent
MODEL_PATH = str(ROOT / "models" / "qwen2.5-7b-instruct-4bit")
ADAPTER_PATH = str(ROOT / "training" / "adapters")

_engine: tuple | None = None  # (model, tokenizer)
_lock = threading.Lock()       # MLX 단일 GPU — 추론 직렬화


def get_engine() -> tuple:
    """최초 호출 시 모델 로딩. 이후 캐시 반환."""
    global _engine
    if _engine is None:
        from mlx_lm import load
        print("모델 로딩 중... (최초 1회)")
        _engine = load(MODEL_PATH, adapter_path=ADAPTER_PATH)
        print("✅ 모델 로딩 완료")
    return _engine


def stream(messages: list[dict], max_tokens: int = 512) -> Generator[str, None, None]:
    """스트리밍 추론 — 토큰 단위로 yield. Lock으로 동시 호출 직렬화."""
    from mlx_lm import stream_generate
    model, tokenizer = get_engine()
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )
    with _lock:
        for response in stream_generate(model, tokenizer, prompt=prompt, max_tokens=max_tokens):
            yield response.text


def generate(messages: list[dict], max_tokens: int = 200) -> str:
    """비스트리밍 추론 — 요약 생성 등 내부 용도."""
    return "".join(stream(messages, max_tokens=max_tokens))


def count_tokens(messages: list[dict]) -> int:
    """전체 메세지 리스트의 토큰 수 계산."""
    _, tokenizer = get_engine()
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=False,
    )
    return len(tokenizer.encode(prompt))
