from Helper.classes import AgentClass
from scarping.entropicNews import getArticles,url_to_markdown
from Helper.convertToChunks import chunk_text
from Db.insertArticle import store_article_with_chunks

def entropicNode(state:AgentClass)->AgentClass:
    articles=getArticles(state["hours"])
    
    article_info=[]
    for article in articles:
        markdown=url_to_markdown(article.url)
        if markdown:
            chunks=chunk_text(markdown)
            print("entropic chunks",len(chunks))
            article_info.append({"title":article.title,"url":article.url,"guid":article.guid,"source":"entropic","published_at":article.published_at})
            content=store_article_with_chunks("entropic",article.title,article.url,article.published_at,chunks,article.guid)
    return {"articles": article_info}
