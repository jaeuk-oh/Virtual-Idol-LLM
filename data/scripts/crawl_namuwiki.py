"""
나무위키 방찬 관련 문서 크롤링
context_type: persona, activity, personal
라이선스: CC BY-NC-SA 2.0 KR (비상업적 사용)
"""

import json
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

OUTPUT_DIR = Path(__file__).parent.parent / "raw" / "namuwiki"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# 수집 대상 문서 정의 (URL 인코딩된 나무위키 제목)
TARGETS = [
    {
        "title": "방찬",
        "url": "https://namu.wiki/w/%EB%B0%A9%EC%B0%AC",
        "context_type": ["persona", "personal"],
        "filename": "bangchan_main.json",
    },
    {
        "title": "방찬/프로듀싱",
        "url": "https://namu.wiki/w/%EB%B0%A9%EC%B0%AC/%ED%94%84%EB%A1%9C%EB%93%80%EC%8B%B1",
        "context_type": ["activity"],
        "filename": "bangchan_producing.json",
    },
    {
        "title": "3RACHA",
        "url": "https://namu.wiki/w/3RACHA",
        "context_type": ["activity", "persona"],
        "filename": "3racha.json",
    },
    {
        "title": "Stray Kids/멤버 간 케미",
        "url": "https://namu.wiki/w/Stray%20Kids/%EB%A9%A4%EB%B2%84%20%EA%B0%84%20%EC%BC%80%EB%AF%B8",
        "context_type": ["persona", "personal"],
        "filename": "skz_chemistry.json",
    },
    {
        "title": "찬의방",
        "url": "https://namu.wiki/w/%EC%B0%AC%EC%9D%98%EB%B0%A9",
        "context_type": ["fan_interaction"],
        "filename": "chans_room.json",
    },
    {
        "title": "Stray Kids",
        "url": "https://namu.wiki/w/Stray%20Kids",
        "context_type": ["activity"],
        "filename": "straykids.json",
    },
]


def fetch_page(url: str) -> str | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        print(f"  ❌ 요청 실패: {e}")
        return None


def parse_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    # 나무위키 본문 영역
    article = soup.find("div", class_=lambda c: c and "wiki-inner-content" in c)
    if not article:
        article = soup.find("article")
    if not article:
        article = soup.body

    # 불필요한 태그 제거
    for tag in article.find_all(["script", "style", "nav", "footer", "aside"]):
        tag.decompose()

    text = article.get_text(separator="\n", strip=True)

    # 빈 줄 정리
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def crawl():
    print("=" * 50)
    print("  나무위키 크롤링 시작")
    print("=" * 50)

    results = []

    for target in TARGETS:
        print(f"\n[{target['title']}] 수집 중...")
        html = fetch_page(target["url"])

        if not html:
            continue

        text = parse_text(html)
        char_count = len(text)

        doc = {
            "source": "namuwiki",
            "title": target["title"],
            "url": target["url"],
            "context_type": target["context_type"],
            "text": text,
            "char_count": char_count,
        }

        out_path = OUTPUT_DIR / target["filename"]
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)

        print(f"  ✅ 저장 완료: {target['filename']} ({char_count:,}자)")
        results.append({"title": target["title"], "chars": char_count, "file": target["filename"]})

        time.sleep(1.5)  # 서버 부하 방지

    # 수집 요약
    print("\n" + "=" * 50)
    print("  수집 완료 요약")
    print("=" * 50)
    total = sum(r["chars"] for r in results)
    for r in results:
        print(f"  {r['title']}: {r['chars']:,}자 → {r['file']}")
    print(f"\n  총 {total:,}자 수집됨")
    print(f"  저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    crawl()
