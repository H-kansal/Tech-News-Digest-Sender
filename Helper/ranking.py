from datetime import datetime,timezone
import numpy as np
from sentence_transformers import SentenceTransformer

# -----------------------------
# LOAD EMBEDDING MODEL (ONCE)
# -----------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------
# UTILITY: COSINE SIMILARITY
# -----------------------------
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# -----------------------------
# AI TOPIC (REFERENCE TEXT)
# -----------------------------
AI_TOPIC_TEXT = """
Artificial intelligence, large language models, LLMs, AI agents,
generative AI, model training, inference, alignment, benchmarks,
AI research, AI safety, machine learning
"""

AI_TOPIC_EMBEDDING = model.encode(AI_TOPIC_TEXT)


# -----------------------------
# 1️⃣ AI RELEVANCE (EMBEDDINGS)
# -----------------------------
def ai_relevance_score(summary: str) -> float:
    """
    Measures how semantically close the article is to AI topics.
    Returns value between 0 and 1.
    """
    summary_embedding = model.encode(summary)
    similarity = cosine_similarity(summary_embedding, AI_TOPIC_EMBEDDING)

    # Normalize similarity to 0–1 range
    return max(0.0, min(similarity, 1.0))


# -----------------------------
# 2️⃣ RECENCY SCORE
# -----------------------------
def recency_score(published_at: str) -> float:
    days_old = (datetime.now(timezone.utc) - published_at).days

    if days_old <= 1:
        return 1.0
    elif days_old <= 3:
        return 0.8
    elif days_old <= 7:
        return 0.5
    else:
        return 0.2


# -----------------------------
# 3️⃣ IMPACT SCORE
# -----------------------------
HIGH_IMPACT_WORDS = [
    "released", "launch", "announced",
    "research", "paper", "model",
    "framework", "policy"
]

def impact_score(text: str) -> float:
    text = text.lower()
    for word in HIGH_IMPACT_WORDS:
        if word in text:
            return 0.9
    return 0.4


# -----------------------------
# 4️⃣ SOURCE CREDIBILITY
# -----------------------------
SOURCE_SCORES = {
    "openai": 1.0,
    "anthropic": 1.0,
    "google": 0.9,
    "microsoft": 0.9,
    "mit": 0.8,
    "medium": 0.5
}

def source_score(source: str) -> float:
    return SOURCE_SCORES.get(source.lower(), 0.6)


# -----------------------------
# 5️⃣ FINAL SCORE
# -----------------------------
def final_score(article: dict) -> float:
    return (
        0.45 * ai_relevance_score(article["summary"]) +
        0.25 * recency_score(article["published_at"]) +
        0.20 * impact_score(article["summary"]) +
        0.10 * source_score(article["source"])
    )


# -----------------------------
# 6️⃣ RANK ARTICLES
# -----------------------------
def rank_ai_articles(article: list):
        return round(final_score(article), 3)
