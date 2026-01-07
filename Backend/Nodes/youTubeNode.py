from Helper.classes import AgentClass
from scarping.youTubeNews import getYoutubeNews
from Helper.youtubeChunk import chunk_youtube_transcript
from Db.insertArticle import store_article_with_chunks

def youTubeNode(state:AgentClass):

    videos=getYoutubeNews(state["hours"])
    article_info=[]
    for video in videos:
        chunks=chunk_youtube_transcript(video.transcript)
        print(" youtube chunks",len(chunks))
        article_info.append({"title":video.title,"url":video.url,"guid":video.video_id,"source":"youtube","published_at":video.published_at})
        content=store_article_with_chunks("youtube",video.title,video.url,video.published_at,chunks,video.video_id) 
    
    return {"articles": article_info}