from Helper.ranking import rank_ai_articles
from Helper.classes import AgentClass
from Db.fetchSummary import fetch_summary_by_content_id

def rankingNode(state: AgentClass) -> AgentClass:
    digests=state["digests"]

    if not digests:
        return {"digest_ranking":[]}
    

    top_n=state["top_n"]
    digest_ranking=[]
    for digest in digests:
        summary=fetch_summary_by_content_id(digest["articleId"])

        score=rank_ai_articles({
            "summary":summary["summary"],
            "published_at":digest["published_at"],
            "source":digest["source"],
        })

        digest_ranking.append({"articleId":digest["articleId"],"score":float(score)})
    
    return {"digest_ranking":digest_ranking[:top_n]}