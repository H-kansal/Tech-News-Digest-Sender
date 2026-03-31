from Helper.classes import AgentClass
from scarping.youTubeNews import getYoutubeNews
from Helper.youtubeChunk import chunk_youtube_transcript
from Db.insertArticle import store_article_with_chunks

def youTubeNode(state: AgentClass):
    videos = getYoutubeNews(state["hours"])
    article_info = []

    for video in videos:
        if not video.transcript:
            print(f"Skipping video (no transcript): {video.title}")
            continue

        chunks = chunk_youtube_transcript(video.transcript)

        if not chunks:
            print(f"Skipping video (empty chunks): {video.title}")
            continue

        print("youtube chunks", len(chunks))

        article_info.append({
            "title": video.title,
            "url": video.url,
            "guid": video.video_id,
            "source": "youtube",
            "published_at": video.published_at
        })

        store_article_with_chunks(
            source="youtube",
            title=video.title,
            url=video.url,
            published_at=video.published_at,
            chunks=chunks,
            guid=video.video_id
        )

    return {"articles": article_info}
