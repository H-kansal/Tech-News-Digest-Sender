from Helper.classes import AgentClass
from Db.connection import SessionLocal
from Db.fetchSummary import fetch_summary_by_content_id
from Db.fetchUser import fetch_active_users
from Db.fetchChunk import fetch_content_by_guid
from Helper.emailContent import send_daily_email

# def emailNode(state:AgentClass):
#     db=SessionLocal()
#     digest_ranking=state["digest_ranking"]
#     ranked_articles=[]
#     for item in digest_ranking:
#         summary=fetch_summary_by_content_id(item["articleId"])
#         content=fetch_content_by_guid(db,item["articleId"])
#         ranked_articles.append({
#             "title":content.title,
#             "url":content.url,
#             "summary":summary["summary"],
#         })
    
#     send_daily_email({"name":"Himanshu"},ranked_articles,"23ucs592@lnmiit.ac.in",subject="Daily AI News Digest")
    
#     return state


def emailNode(state: AgentClass):
    db = SessionLocal()
    digest_ranking = state["digest_ranking"]
    ranked_articles = []
    # Build email content once
    for item in digest_ranking:
        summary = fetch_summary_by_content_id(item["articleId"])
        content = fetch_content_by_guid(db, item["articleId"])

        if not summary or not content:
            continue
        
        ranked_articles.append({
            "title": content.title,
            "url": content.url,
            "summary": summary["summary"],
        })
    db.close()
    if not ranked_articles:
        return state
    # 🔑 FETCH ALL ACTIVE USERS
    users = fetch_active_users()
    for user in users:
        send_daily_email({"name":user.email.split("@")[0]},ranked_articles,user.email,subject="Daily AI News Digest")
        print("Email sent to:",user.email)
    return state