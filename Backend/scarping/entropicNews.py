from datetime import datetime, timedelta, timezone
from typing import List, Optional
import feedparser
from docling.document_converter import DocumentConverter
from pydantic import BaseModel


class AnthropicArticle(BaseModel):
    title: str
    description: str
    url: str
    guid: str
    published_at: datetime
    category: Optional[str] = None

rss_urls = [
            "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_news.xml",
            "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_research.xml",
            "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_engineering.xml",
        ]

converter = DocumentConverter()

def get_articles(hours: int = 144) -> List[AnthropicArticle]:
    now = datetime.now(timezone.utc)
    cutoff_time = now - timedelta(hours=hours)
    articles = []
    seen_guids = set()
    
    for rss_url in rss_urls:
        feed = feedparser.parse(rss_url)  # read the all articles
        if not feed.entries:
            continue
        
        for entry in feed.entries:    #now filter the articles one by one
            published_parsed = getattr(entry, "published_parsed", None)
            if not published_parsed:
                continue
            
            published_time = datetime(*published_parsed[:6], tzinfo=timezone.utc)
            if published_time >= cutoff_time:
                guid = entry.get("id", entry.get("link", ""))
                if guid not in seen_guids:
                    seen_guids.add(guid)
                    articles.append(AnthropicArticle(
                        title=entry.get("title", ""),
                        description=entry.get("description", ""),
                        url=entry.get("link", ""),
                        guid=guid,
                        published_at=published_time,
                        category=entry.get("tags", [{}])[0].get("term") if entry.get("tags") else None
                    ))
    
    return articles

def url_to_markdown(url: str) -> Optional[str]:
    try:
        result = converter.convert(url)
        return result.document.export_to_markdown()
    except Exception:
        return None



def getArticles(hours: int = 144) -> List[AnthropicArticle]:
    articles: List[AnthropicArticle] = get_articles(hours)
    print(len(articles))
    return articles

