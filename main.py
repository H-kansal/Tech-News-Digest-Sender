from fastapi import FastAPI
from dotenv import load_dotenv
import logging
import os

from Db.connection import engine, Base
from Db.models import User
from routes.user import router as user_router
from daily_digest import daily_news_digest_graph
from uvicorn import run as app_run

# Load env
load_dotenv()

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(
    title="AI Digest Backend",
    description="Backend service for AI News Digest",
    version="1.0.0"
)

# Routes
app.include_router(user_router, tags=["Users"])

# Health check
@app.get("/")
def health():
    return {"status": "ok", "message": "AI Digest backend is running"}

# Manual trigger (dev only)
@app.post("/run-daily")
def run_daily(hours: int = 24, top_n: int = 10):
    if os.getenv("ENV") == "production":
        return {"error": "Endpoint disabled in production"}
    
    logger.info("Manual daily pipeline triggered")
    return daily_news_digest_graph(hours=hours, top_n=top_n)

if __name__ == "__main__":
    app_run(app, host="0.0.0.0", port=8000)