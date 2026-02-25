"""raw 데이터 + 합성 대화 → ChatML JSONL 변환
train.jsonl / valid.jsonl (90/10 split)

사용법:
    python data/scripts/convert.py
    python data/scripts/convert.py --dry-run  # 통계만 출력, 파일 저장 안 함
"""

import argparse
import json
import random
from pathlib import Path

PROCESSED_DIR = Path(__file__).parent.parent / "processed"
RAW_DIR = Path(__file__).parent.parent / "raw"
SYSTEM_PROMPT_PATH = Path(__file__).parent.parent.parent / "persona" / "system_prompt.txt"
SYNTHETIC_PATH = PROCESSED_DIR / "synthetic_conversations.json"

SEED = 42
TRAIN_RATIO = 0.9


def load_system_prompt() -> str:
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()


def load_synthetic(system_prompt: str) -> list[dict]:
    """합성 대화 데이터 로드 후 system prompt 삽입"""
    if not SYNTHETIC_PATH.exists():
        print(f"⚠ 합성 대화 파일 없음: {SYNTHETIC_PATH}")
        return []

    data = json.loads(SYNTHETIC_PATH.read_text(encoding="utf-8"))
    samples = []
    for item in data:
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(item["messages"])
        samples.append({"messages": messages})
    return samples


def load_youtube_en(
    system_prompt: str, chunk_size: int = 400, max_per_file: int = 10
) -> list[dict]:
    """YouTube 영어 자막에서 찬의방 스타일 모노로그 청크 추출
    - 한국어 자막은 노이즈가 많아 제외
    - 짧거나 [음악] 태그가 포함된 청크 제외
    """
    samples = []
    yt_dir = RAW_DIR / "youtube"
    if not yt_dir.exists():
        return samples

    user_prompts = [
        "찬의방에서 오늘 무슨 얘기 했어요?",
        "오늘 방송에서 어떤 이야기 나눴어요?",
        "팬들한테 하고 싶은 얘기 있어요?",
        "요즘 어때요?",
        "뭔가 하고 싶은 말 있어요?",
        "Hey Chan, what's up?",
    ]

    for f in sorted(yt_dir.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d["lang"] != "en":
            continue

        text = d["text"]
        chunks = []
        for i in range(0, len(text) - chunk_size, chunk_size):
            chunk = text[i : i + chunk_size].strip()
            if len(chunk) >= 150 and "[음악]" not in chunk:
                chunks.append(chunk)

        for i, chunk in enumerate(chunks[:max_per_file]):
            prompt = user_prompts[i % len(user_prompts)]
            samples.append(
                {
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                        {"role": "assistant", "content": chunk},
                    ]
                }
            )

    return samples


def split_and_save(samples: list[dict], dry_run: bool = False) -> None:
    random.seed(SEED)
    random.shuffle(samples)

    split = int(len(samples) * TRAIN_RATIO)
    train = samples[:split]
    valid = samples[split:]

    print(f"\n총 {len(samples)}개 샘플")
    print(f"  train : {len(train)}개")
    print(f"  valid : {len(valid)}개")

    if dry_run:
        print("\n[dry-run] 파일을 저장하지 않습니다.")
        return

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    for name, data in [("train.jsonl", train), ("valid.jsonl", valid)]:
        path = PROCESSED_DIR / name
        with open(path, "w", encoding="utf-8") as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"  ✅ {path}")


def main():
    parser = argparse.ArgumentParser(description="raw 데이터 → ChatML JSONL 변환")
    parser.add_argument(
        "--dry-run", action="store_true", help="파일 저장 없이 통계만 출력"
    )
    args = parser.parse_args()

    system_prompt = load_system_prompt()

    synthetic = load_synthetic(system_prompt)
    print(f"합성 대화     : {len(synthetic)}개")

    yt_samples = load_youtube_en(system_prompt)
    print(f"YouTube 영어  : {len(yt_samples)}개")

    all_samples = synthetic + yt_samples
    split_and_save(all_samples, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
