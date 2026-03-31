from datetime import datetime, timedelta, timezone
from typing import List, Optional
import feedparser
import cloudscraper
from docling.document_converter import DocumentConverter
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup

class OpenAIArticle(BaseModel):
    title: str
    description: str
    url: str
    guid: str
    published_at: datetime
    category: Optional[str] = None
    

class OpenAIScraper:
    def __init__(self):
        self.rss_url = "https://openai.com/news/rss.xml"
        self.converter = DocumentConverter()

    def get_articles(self, hours: int = 24) -> List[OpenAIArticle]:
        feed = feedparser.parse(self.rss_url)
        if not feed.entries:
            return []

        now = datetime.now(timezone.utc)
        cutoff_time = now - timedelta(hours=hours)

        articles = []
        seen_guids = set()

        for entry in feed.entries:
            published_parsed = getattr(entry, "published_parsed", None)
            if not published_parsed:
                continue

            published_time = datetime(*published_parsed[:6], tzinfo=timezone.utc)
            if published_time < cutoff_time:
                continue

            guid = (
                entry.get("id")
                or entry.get("guid")
                or entry.get("link")
            )

            if not guid or guid in seen_guids:
                continue

            seen_guids.add(guid)

            category = None
            if entry.get("tags"):
                category = entry["tags"][0].get("term")

            articles.append(OpenAIArticle(
                title=entry.get("title", ""),
                description=entry.get("description", ""),
                url=entry.get("link", ""),
                guid=guid,
                published_at=published_time,
                category=category
            ))

        return articles


    # def url_to_markdown(self, url: str) -> Optional[str]:
    #     try:
    #         result = self.converter.convert(url)
    #         return result.document.export_to_markdown()
    #     except Exception:
    #         return None




def url_to_markdown(url: str):
        try:
            scraper = cloudscraper.create_scraper()
            response = scraper.get(url)
            soup = BeautifulSoup(response.text, "html.parser")

            article_content = soup.find("article")
            if not article_content:
                return None

            return article_content.get_text(separator="\n", strip=True)
        except Exception as e:
            print("Error:", e)
            return None

def fetch_Articles(hours: int = 24):
    scraper = OpenAIScraper()
    articles: List[OpenAIArticle] = scraper.get_articles(hours=144)
    # # print(articles)
    # markdowns = []
    # # print("articles:", articles)
    # for article in articles:
    #     markdown = scraper.url_to_markdown(article.url)
    #     if markdown:
    #         markdowns.append(markdown)
    #         # print("markdown:", markdown)
    # # print(markdowns)

    return articles