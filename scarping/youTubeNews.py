from datetime import datetime, timedelta, timezone
from typing import List, Optional
import os
import time
import feedparser
from pydantic import BaseModel
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from youtube_transcript_api.proxies import WebshareProxyConfig


# -----------------------------
# DATA MODELS
# -----------------------------

class ChannelVideo(BaseModel):
    title: str
    url: str
    video_id: str
    published_at: datetime
    transcript: Optional[str] = None


# -----------------------------
# TRANSCRIPT API SETUP (PROXY)
# -----------------------------

proxy_config = None
proxy_username = os.getenv("PROXY_USERNAME")
proxy_password = os.getenv("PROXY_PASSWORD")

if proxy_username and proxy_password:
    proxy_config = WebshareProxyConfig(
        proxy_username=proxy_username,
        proxy_password=proxy_password
    )

print("Proxy Enabled:", proxy_config is not None)

transcript_api = YouTubeTranscriptApi(
    proxy_config=proxy_config
)


# -----------------------------
# HELPERS
# -----------------------------

def extract_video_id(video_url: str) -> str:
    if "youtube.com/watch?v=" in video_url:
        return video_url.split("v=")[1].split("&")[0]
    if "youtube.com/shorts/" in video_url:
        return video_url.split("shorts/")[1].split("?")[0]
    if "youtu.be/" in video_url:
        return video_url.split("youtu.be/")[1].split("?")[0]
    return video_url


def fetch_transcript(video_id: str) -> Optional[str]:
    try:
        transcript = transcript_api.fetch(video_id)

        return " ".join(snippet.text for snippet in transcript.snippets)

    except (TranscriptsDisabled, NoTranscriptFound):
        print(f"No transcript available for {video_id}")
        return None

    except Exception as e:
        print(f"Error for {video_id}: {str(e)}")
        time.sleep(2)
    
    return None


# -----------------------------
# CORE FUNCTION
# -----------------------------

def scrape_channel_videos(
    channel_id: str,
    hours: int = 24
) -> List[ChannelVideo]:

    rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    feed = feedparser.parse(rss_url)

    if not feed.entries:
        print(f"No entries found for channel {channel_id}")
        return []

    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    results: List[ChannelVideo] = []

    for entry in feed.entries[:3]:   # LIMIT to avoid blocking
        try:
            if "/shorts/" in entry.link:
                continue

            published_time = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)

            if published_time < cutoff_time:
                continue

            video_id = extract_video_id(entry.link)

            transcript = fetch_transcript(video_id)

            results.append(ChannelVideo(
                title=entry.title,
                url=entry.link,
                video_id=video_id,
                published_at=published_time,
                transcript=transcript
            ))

            time.sleep(1.5)  # DELAY to avoid rate limit

        except Exception as e:
            print(f"Error processing video {entry.link}: {str(e)}")

    return results


# -----------------------------
# MAIN FUNCTION
# -----------------------------

def getYoutubeNews(hours: int = 168) -> List[ChannelVideo]:

    CHANNEL_IDS = [
        "UClXAalunTPaX1YV185DWUeg",
        "UCKelCK4ZaO6HeEI1KQjqzWA"
    ]

    all_videos: List[ChannelVideo] = []

    for CHANNEL_ID in CHANNEL_IDS:
        print(f"Fetching channel: {CHANNEL_ID}")
        videos = scrape_channel_videos(CHANNEL_ID, hours)
        all_videos.extend(videos)

    print(f"Fetched total {len(all_videos)} videos\n")

    return all_videos