from datetime import datetime, timedelta, timezone
from typing import List, Optional
import feedparser
from docling.document_converter import DocumentConverter
from pydantic import BaseModel
import cloudscraper
from bs4 import BeautifulSoup
from markdownify import markdownify as md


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

# def url_to_markdown(url: str) -> Optional[str]:
#     try:
#         scraper = cloudscraper.create_scraper(
#             browser={
#                 "browser": "chrome",
#                 "platform": "windows",
#                 "mobile": False
#             }
#         )

#         headers = {
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
#             "Accept-Language": "en-US,en;q=0.9",
#         }

#         response = scraper.get(url, headers=headers, timeout=15)

#         if response.status_code != 200:
#             print(f"Blocked or failed: {response.status_code}")
#             return None

#         soup = BeautifulSoup(response.text, "html.parser")

#         # Try extracting main article content
#         article = soup.find("article")

#         if not article:
#             # fallback: try main tag
#             article = soup.find("main")

#         if not article:
#             print("No article content found")
#             return None

#         # Convert HTML to markdown
#         markdown_content = md(str(article))

#         return markdown_content.strip()

#     except Exception as e:
#         print("Error in scraping:", e)
#         return None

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