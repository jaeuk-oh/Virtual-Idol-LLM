"""
인터뷰 기사 크롤링 (Soompi, Koreaboo, allkpop)
context_type: activity, persona
"""

import json
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

OUTPUT_DIR = Path(__file__).parent.parent / "raw" / "interviews"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# Bang Chan 관련 인터뷰 URL 목록
# 실제 기사 URL을 여기에 추가
INTERVIEW_URLS = [
    # Soompi
    # "https://www.soompi.com/article/...",

    # Koreaboo
    # "https://www.koreaboo.com/...",

    # allkpop
    # "https://www.allkpop.com/article/...",
]

# 사이트별 본문 선택자
SELECTORS = {
    "soompi.com": {
        "body": ["div.article-content", "div.post-content"],
        "context_type": ["activity", "persona"],
    },
    "koreaboo.com": {
        "body": ["div.entry-content", "article"],
        "context_type": ["persona", "fan_interaction"],
    },
    "allkpop.com": {
        "body": ["div.article-content", "div.story-body"],
        "context_type": ["activity", "persona"],
    },
    "harpersbazaar.com": {
        "body": ["div.article-body", "article"],
        "context_type": ["persona", "activity"],
    },
    "default": {
        "body": ["article", "main", "div.content"],
        "context_type": ["activity"],
    },
}


def get_domain(url: str) -> str:
    parsed = urlparse(url)
    domain = parsed.netloc.replace("www.", "")
    for key in SELECTORS:
        if key in domain:
            return key
    return "default"


def fetch_article(url: str) -> dict | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # 제목 추출
        title = ""
        for tag in ["h1", "h2"]:
            el = soup.find(tag)
            if el:
                title = el.get_text(strip=True)
                break

        # 본문 추출
        domain = get_domain(url)
        config = SELECTORS[domain]
        body_text = ""

        for selector in config["body"]:
            el = soup.select_one(selector)
            if el:
                for unwanted in el.find_all(["script", "style", "aside", "nav"]):
                    unwanted.decompose()
                body_text = el.get_text(separator="\n", strip=True)
                break

        if not body_text:
            body_text = soup.body.get_text(separator="\n", strip=True) if soup.body else ""

        return {
            "source": "interview",
            "domain": domain,
            "url": url,
            "title": title,
            "context_type": config["context_type"],
            "text": body_text,
            "char_count": len(body_text),
        }

    except Exception as e:
        print(f"  ❌ 실패 ({url}): {e}")
        return None


def url_to_filename(url: str) -> str:
    parsed = urlparse(url)
    slug = parsed.path.strip("/").replace("/", "_")[:80]
    return f"{slug}.json"


def crawl():
    if not INTERVIEW_URLS:
        print("⚠ INTERVIEW_URLS 목록이 비어있습니다.")
        print("  data/scripts/crawl_interviews.py 파일의 INTERVIEW_URLS에 URL을 추가하세요.")
        return

    print(f"총 {len(INTERVIEW_URLS)}개 기사 수집 시작")
    print("=" * 50)

    success, fail = 0, 0
    for i, url in enumerate(INTERVIEW_URLS, 1):
        print(f"[{i}/{len(INTERVIEW_URLS)}] {url[:60]}...")
        doc = fetch_article(url)

        if doc:
            filename = url_to_filename(url)
            out_path = OUTPUT_DIR / filename
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)
            print(f"  ✅ {doc['title'][:40]} ({doc['char_count']:,}자)")
            success += 1
        else:
            fail += 1

        time.sleep(1.5)

    print("\n" + "=" * 50)
    print(f"  완료: {success}개 성공 / {fail}개 실패")
    print(f"  저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    crawl()
