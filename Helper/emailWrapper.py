
import os
from dotenv import load_dotenv
import markdown

load_dotenv()







def digest_to_html(digest_response):

    # If digest has markdown output
    if hasattr(digest_response, "to_markdown"):
        return markdown_to_html(digest_response.to_markdown())

    # If already markdown string
    if isinstance(digest_response, str):
        return markdown_to_html(digest_response)

    # Structured digest object
    html_parts = []

    greeting = markdown.markdown(digest_response.introduction.greeting)
    intro = markdown.markdown(digest_response.introduction.introduction)

    html_parts.append(f"<div><strong>{greeting}</strong></div>")
    html_parts.append(f"<div>{intro}</div>")
    html_parts.append("<hr>")

    for article in digest_response.articles:
        html_parts.append(f"<h3>{html_escape.escape(article.title)}</h3>")
        html_parts.append(markdown.markdown(article.summary))
        html_parts.append(
            f'<p><a href="{html_escape.escape(article.url)}">Read more →</a></p>'
        )
        html_parts.append("<hr>")

    return markdown_to_html("\n".join(html_parts))

