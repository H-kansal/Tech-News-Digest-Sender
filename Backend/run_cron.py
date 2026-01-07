from dotenv import load_dotenv
import logging

from daily_digest import daily_news_digest_graph

# Load env vars
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

if __name__ == "__main__":
    logging.info("Starting daily AI digest cron job")

    result = daily_news_digest_graph(hours=24, top_n=5)

    logging.info("Daily AI digest cron job completed")
