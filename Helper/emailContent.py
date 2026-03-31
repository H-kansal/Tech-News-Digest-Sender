import os
from datetime import datetime
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from langsmith import traceable
import html as html_escape
import markdown
import json


groq_api_key = os.getenv("GROQ_API_KEY")
email = os.getenv("MY_EMAIL")
password = os.getenv("APP_PASSWORD")

from Helper.LLM import getLLM
llm=getLLM()

EMAIL_INTRO_PROMPT = """
    You are an expert email writer specializing in creating engaging,
    personalized AI news digests.

    Your task is to write a warm, professional email introduction.

    RULES:
    - Greet the user by name
    - Include the current date
    - Briefly preview the top 10 ranked articles
    - Keep it concise (2–3 sentences)
    - Do NOT mention scores explicitly
    - Do NOT add information not present in the article list

    USER DETAILS:
    Name: {name}
    Date: {current_date}

    TOP 10 RANKED ARTICLES:
    {article_preview}

    Return ONLY valid JSON in this format:

    {{
    "greeting": "...",
    "introduction": "..."
    }}
"""


@traceable(name="generate_email_introduction")
def generate_email_introduction(user_profile, ranked_articles):
    name = user_profile.get("name", "there")
    current_date = datetime.now().strftime("%B %d, %Y")

    if not ranked_articles:
        return {
            "greeting": f"Hey {name}, here is your daily AI news digest for {current_date}.",
            "introduction": "No articles were ranked today."
        }

    top_articles = ranked_articles

    article_preview = "\n".join(
        f"{idx + 1}. {article.get('title', 'N/A')}"
        for idx, article in enumerate(top_articles)
    )


    prompt = PromptTemplate(
        template=EMAIL_INTRO_PROMPT,
        input_variables=["name", "current_date", "article_preview"]
    )

    chain=prompt | llm

    response = chain.invoke({
        "name": name,
        "current_date": current_date,
        "article_preview": article_preview
    })
    try:
        return json.loads(response.content)
    
    except Exception as e:
        print("Intro generation failed:", e)
        return {
            "greeting": f"Hey {name}, here is your daily AI news digest for {current_date}.",
            "introduction": "Here are the top AI news articles ranked for you today."
        }


def build_full_email(user_profile, ranked_articles):
    intro = generate_email_introduction(user_profile, ranked_articles)

    email = ""
    email += f"{intro['greeting']}\n\n"
    email += f"{intro['introduction']}\n\n"
    email += "---\n\n"

    for article in ranked_articles:
        email += f"## {article.get('title', 'Untitled')}\n\n"
        email += f"{article.get('summary', '')}\n\n"
        email += f"[Read more →]({article.get('url', '#')})\n\n"
        email += "---\n\n"
    
    return email



def markdown_to_html(markdown_text: str) -> str:

    html_content = markdown.markdown(markdown_text, extensions=["extra", "nl2br"])

    return f"""<!DOCTYPE html>
            <html>
            <head>
            <meta charset="utf-8">
            <style>
            body {{
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: auto;
            padding: 20px;
            line-height: 1.6;
            }}
            h3 {{ margin-top: 20px; }}
            a {{ color: #0066cc; text-decoration: none; }}
            hr {{ border: none; border-top: 1px solid #e5e5e5; margin: 20px 0; }}
            </style>
            </head>
            <body>
            {html_content}
            </body>
            </html>
        """


def send_email(subject: str, body_text: str, body_html: str = None, recipients: list = None):

    sender_email, app_password = email, password

    if recipients is None:
        recipients = [sender_email]

    recipients = [r for r in recipients if r]
    if not recipients:
        raise ValueError("No valid recipients provided")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = ", ".join(recipients)

    msg.attach(MIMEText(body_text, "plain"))

    if body_html:
        msg.attach(MIMEText(body_html, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, app_password)
        smtp.sendmail(sender_email, recipients, msg.as_string())



def send_daily_email(user_profile,ranked_articles,recipient_email,subject="Daily AI News Digest"):
    # 1. Build markdown email
    body_markdown = build_full_email(user_profile, ranked_articles)

    # 2. Convert markdown to HTML
    html_body = markdown_to_html(body_markdown)

    # 3. Send email
    send_email(
        subject=subject,
        body_text=body_markdown,
        body_html=html_body,
        recipients=[recipient_email],
    )




# ranked_articles = [{'title': 'Dec 19, 2025AlignmentIntroducing Bloom: an open source tool for automated behavioral evaluations', 'url': 'https://www.anthropic.com/research/bloom', 'summary': 'Anthropic’s open‑source Bloom framework automates the generation and scoring of behavior‑specific evaluation suites for large language models, replacing hand‑crafted tests with a reproducible four‑stage pipeline that parses a behavior description, creates diverse scenarios, runs parallel rollouts, and judges the results with models like Claude\u202fOpus\u202f4.1. In its initial rollout, Bloom assessed four misalignment traits across 16 frontier models, achieving high correlation with human labels and clearly distinguishing baseline from misaligned systems. Integrated with tools such as Weights\u202f&\u202fBiases and offering filtering, export, and visualization features, Bloom delivers scalable, transparent, and repeatable safety testing, enabling the AI community to benchmark, monitor, and mitigate risky model behaviors more efficiently.'}, {'title': 'Effective Context Engineering for AI Agents (why agents still fail in practice)', 'url': 'https://www.youtube.com/watch?v=nkJXADeI62c', 'summary': 'The video explains that the gap between impressive AI‑agent demos and real‑world products is largely due to poor context engineering, which goes beyond simple prompt design to manage all relevant tokens—documents, tool specs, memory, and reasoning steps—within a limited context window. Overloading the model harms accuracy, so engineers should use concise, positive‑example prompts, break large prompts into modular sub‑prompts, employ routing agents, and apply retrieval‑augmented generation with chunking and reranking. Dynamic memory management (summarising or pruning) and state‑driven prompt swapping keep interactions reliable over many turns. While autonomous agents that invoke tools are powerful for interactive tasks, most production scenarios benefit from deterministic, single‑prompt pipelines. Following best‑practice templates, tracing tools, and iterative refinement enables teams to build scalable, reliable LLM‑driven applications.'}]



# send_daily_email({"name":"Himanshu"},ranked_articles,"23ucs592@lnmiit.ac.in",subject="Daily AI News Digest")