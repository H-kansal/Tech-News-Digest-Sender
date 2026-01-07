# 🧠 AI News Digest System  
### Agentic AI Pipeline for Daily AI Insights

An **agentic AI-powered news aggregation and summarization system** that automatically collects AI-related content, filters relevance using LLM-based decision agents, performs **hierarchical summarization**, ranks insights deterministically, and delivers a **daily email digest** to subscribed users.

The system is built using **LangGraph**, **FastAPI**, **cron jobs**, and a **Streamlit frontend**, following clean backend architecture and agentic design principles.

---

## ✨ Features

### 🔍 Multi-Source AI News Ingestion
- Scrapes AI-related content from multiple trusted sources:
  - Anthropic blogs (News, Research, Engineering)
  - OpenAI product and research updates
  - Curated YouTube channels (RSS feeds + transcript extraction)

---

### 🧠 Agentic Relevance Filtering (LangGraph)
- Uses an LLM-powered **DecideNode** to:
  - Evaluate relevance and information quality
  - Filter out low-value, repetitive, or irrelevant content
- Prevents unnecessary summarization and reduces compute cost

---

### 📄 Hierarchical Summarization Pipeline
- Optimized for long-form content:
  - Articles and transcripts are split into chunks
  - Each chunk is summarized independently
  - Chunk summaries are merged into a final **structured digest**
- Ensures accuracy, completeness, and scalability

---

### 🏆 Deterministic Content Ranking
- Ranks summaries using deterministic rules based on:
  - Source credibility
  - Information richness
  - Content freshness
- Selects top-N items for final delivery

---

### 📧 Automated Daily Email Delivery
- Fully automated daily execution using **cron jobs**
- Sends curated AI news digests to all subscribed users
- Clean, readable HTML email format

---

### 👤 User Management & Subscriptions
- **Streamlit frontend** for user interaction:
  - User signup and login
  - Email verification
  - Subscribe / unsubscribe functionality
- Database-driven user management (no hard-coded users)

---

### 🔐 Production-Safe Architecture
- No auto-posting to social platforms
- Database as the single source of truth
- Safe defaults with no irreversible actions
- Designed for **human-in-the-loop** extensions

---

## 🏗️ System Architecture
    Streamlit Frontend
    ↓
    FastAPI Backend (User Management)
    ↓
    Database (Users, Content, Chunks, Summaries)
    ↑
    Cron Job (Daily Trigger)
    ↓
    LangGraph Pipeline
    (Scrape → Decide → Digest → Rank → Email)


---

## 🧩 Tech Stack

- **LangGraph** – Agentic workflow orchestration  
- **LangChain + LLMs (Groq)** – Summarization & decision-making  
- **FastAPI** – Backend APIs  
- **Streamlit** – Frontend UI  
- **SQLite** – Persistent storage  
- **Cron** – Scheduled daily execution  

---

## 🚀 Future Enhancements

- Human-in-the-loop content approval
- Personalized digests per user interest
- Multi-language summaries
- Web dashboard for historical digests
- Analytics on content engagement

---

## 📌 Design Philosophy

- Agent-first architecture
- Deterministic > heuristic where possible
- Cost-aware LLM usage
- Production-ready, extensible, and safe-by-default
