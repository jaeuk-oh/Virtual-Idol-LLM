"""
Genius API를 통한 Stray Kids / 방찬 가사 수집
context_type: music_knowledge (팬이 노래 언급 시 참조용 — 직접 출력 금지)

사용법:
    GENIUS_API_TOKEN=your_token python data/scripts/crawl_lyrics.py

Genius API 토큰 발급:
    https://genius.com/api-clients 에서 무료 발급 가능
    .env 파일에 GENIUS_API_TOKEN=xxx 형태로 저장
"""

import json
import os
import time
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent.parent / "raw" / "lyrics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 수집 대상 아티스트 및 키워드
TARGET_ARTISTS = [
    "Stray Kids",
    "3RACHA",
]

# 방찬 솔로/유닛곡 직접 지정
DIRECT_SONGS = [
    ("인정하기 싫어", "Bang Chan"),
    ("Connected", "Bang Chan"),
    ("Eternity", "Bang Chan"),
    ("Drive", "Bang Chan"),
]


def crawl():
    token = os.getenv("GENIUS_API_TOKEN")
    if not token:
        print("❌ GENIUS_API_TOKEN 환경변수가 설정되지 않았습니다.")
        print("   .env 파일에 GENIUS_API_TOKEN=your_token 추가 후 실행하세요.")
        return

    try:
        import lyricsgenius
    except ImportError:
        print("❌ lyricsgenius 패키지가 필요합니다: uv add lyricsgenius")
        return

    genius = lyricsgenius.Genius(
        token,
        skip_non_songs=True,
        excluded_terms=["(Remix)", "(Live)", "(Demo)"],
        verbose=False,
    )

    print("=" * 50)
    print("  Genius 가사 수집 시작")
    print("=" * 50)

    total = 0

    for artist_name in TARGET_ARTISTS:
        print(f"\n[{artist_name}] 검색 중...")
        try:
            artist = genius.search_artist(artist_name, max_songs=100, sort="popularity")
            if not artist:
                print(f"  ❌ 아티스트를 찾을 수 없음: {artist_name}")
                continue

            for song in artist.songs:
                if not song.lyrics:
                    continue

                doc = {
                    "source": "genius",
                    "artist": artist_name,
                    "title": song.title,
                    "url": song.url,
                    "context_type": ["music_knowledge"],
                    "usage_note": "팬이 이 곡을 먼저 언급할 때만 참조. 직접 출력 금지.",
                    "lyrics": song.lyrics,
                    "char_count": len(song.lyrics),
                }

                filename = f"{artist_name}_{song.title}".replace(" ", "_").replace("/", "-")[:80] + ".json"
                out_path = OUTPUT_DIR / filename
                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(doc, f, ensure_ascii=False, indent=2)

                print(f"  ✅ {song.title} ({len(song.lyrics):,}자)")
                total += 1
                time.sleep(0.5)

        except Exception as e:
            print(f"  ❌ 오류: {e}")

    print("\n" + "=" * 50)
    print(f"  총 {total}곡 수집 완료")
    print(f"  저장 위치: {OUTPUT_DIR}")
    print("\n  ⚠ 가사 데이터는 music_knowledge 컨텍스트 전용입니다.")
    print("  ⚠ 팬이 해당 곡을 먼저 언급할 때만 참조하고 직접 출력하지 마세요.")


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    crawl()
