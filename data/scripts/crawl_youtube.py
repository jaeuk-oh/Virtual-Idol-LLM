"""
YouTube 자막 수집 스크립트 (youtube-transcript-api)
context_type: fan_interaction (찬의방), activity (콘텐츠)

사용법:
    # 단일 비디오
    python data/scripts/crawl_youtube.py --video VIDEO_ID

    # 비디오 ID 목록 파일
    python data/scripts/crawl_youtube.py --id-file data/scripts/youtube_ids.txt

    # 플레이리스트 (yt-dlp로 ID 추출 후 사용)
    yt-dlp --flat-playlist --print id "PLAYLIST_URL" > data/scripts/youtube_ids.txt
    python data/scripts/crawl_youtube.py --id-file data/scripts/youtube_ids.txt
"""

import argparse
import json
import time
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled

OUTPUT_DIR = Path(__file__).parent.parent / "raw" / "youtube"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 콘텐츠 시리즈별 context_type 매핑
SERIES_CONTEXT = {
    "chans_room": ["fan_interaction", "personal"],
    "2kids_room": ["persona", "personal"],
    "skz_code": ["persona", "activity"],
    "racha_log": ["personal"],
    "default": ["fan_interaction"],
}

LANG_PRIORITY = ["ko", "en"]
_api = YouTubeTranscriptApi()


def fetch_transcript(video_id: str, retries: int = 3) -> dict | None:
    """자막 가져오기 — 한국어 우선, 없으면 영어. IP 차단 시 재시도"""
    for attempt in range(retries):
        for lang in LANG_PRIORITY:
            try:
                fetched = _api.fetch(video_id, languages=[lang])
                segments = [{"text": s.text, "start": s.start, "duration": s.duration} for s in fetched]
                text = " ".join(s["text"] for s in segments)
                return {"lang": lang, "text": text, "segments": segments}
            except NoTranscriptFound:
                continue
            except TranscriptsDisabled:
                return None
            except Exception as e:
                err = str(e)
                if "blocking" in err or "IP" in err:
                    wait = (attempt + 1) * 10
                    print(f"    ⚠ IP 제한 감지 — {wait}초 대기 후 재시도 ({attempt+1}/{retries})")
                    time.sleep(wait)
                    break
                else:
                    print(f"    ⚠ 오류: {e}")
                    return None
    return None


def process_video(video_id: str, series: str = "default") -> bool:
    out_path = OUTPUT_DIR / f"{video_id}.json"
    if out_path.exists():
        print(f"  ⏭ 이미 존재: {video_id}")
        return True

    result = fetch_transcript(video_id)
    if not result:
        print(f"  ❌ 자막 없음: {video_id}")
        return False

    doc = {
        "source": "youtube",
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "series": series,
        "context_type": SERIES_CONTEXT.get(series, SERIES_CONTEXT["default"]),
        "lang": result["lang"],
        "text": result["text"],
        "char_count": len(result["text"]),
        "segments": result["segments"],
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    print(f"  ✅ {video_id} ({result['lang']}) — {len(result['text']):,}자")
    return True


def main():
    parser = argparse.ArgumentParser(description="YouTube 자막 수집")
    parser.add_argument("--video", help="단일 YouTube 비디오 ID")
    parser.add_argument("--id-file", help="비디오 ID 목록 파일 (한 줄에 하나씩)")
    parser.add_argument("--series", default="default", help="콘텐츠 시리즈 태그", choices=list(SERIES_CONTEXT.keys()))
    parser.add_argument("--delay", type=float, default=1.0, help="요청 간 딜레이 (초)")
    args = parser.parse_args()

    video_ids = []

    if args.video:
        video_ids = [args.video.strip()]
    elif args.id_file:
        id_file = Path(args.id_file)
        if not id_file.exists():
            print(f"❌ 파일 없음: {id_file}")
            return
        video_ids = [line.strip() for line in id_file.read_text().splitlines() if line.strip()]
    else:
        parser.print_help()
        return

    print(f"\n총 {len(video_ids)}개 비디오 처리 시작 (시리즈: {args.series})")
    print("=" * 50)

    success, fail = 0, 0
    for i, vid in enumerate(video_ids, 1):
        print(f"[{i}/{len(video_ids)}] {vid}")
        if process_video(vid, series=args.series):
            success += 1
        else:
            fail += 1
        time.sleep(args.delay)

    print("\n" + "=" * 50)
    print(f"  완료: {success}개 성공 / {fail}개 실패")
    print(f"  저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
