# db_helpers.py
import json
from Db.connection import SessionLocal
from Db.models import ContentSummary


def fetch_summary_by_content_id(content_id: str) -> dict | None:
    """
    Fetch summary + key points for a single content item.
    """

    session = SessionLocal()

    try:
        row = (
            session.query(ContentSummary)
            .filter(ContentSummary.content_id == content_id)
            .first()
        )

        if not row:
            return None

        return {
            "content_id": row.content_id,
            "summary": row.summary,
            "key_points": json.loads(row.key_points),
        }

    finally:
        session.close()
