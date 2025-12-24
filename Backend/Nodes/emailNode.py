from Helper.classes import AgentClass
from Db.connection import SessionLocal
from Db.fetchSummary import fetch_summary_by_content_id
from Db.fetchChunk import fetch_content_by_guid
from Helper.emailContent import send_daily_email

def emailNode(state:AgentClass):
    db=SessionLocal()
    digest_ranking=state["digest_ranking"]
    ranked_articles=[]
    for item in digest_ranking:
        summary=fetch_summary_by_content_id(item["articleId"])
        content=fetch_content_by_guid(db,item["articleId"])
        ranked_articles.append({
            "title":content.title,
            "url":content.url,
            "summary":summary["summary"],
        })
    
    send_daily_email({"name":"Himanshu"},ranked_articles,"23ume531@lnmiit.ac.in",subject="Daily AI News Digest")
    
    return state

