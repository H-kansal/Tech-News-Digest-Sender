# db_helpers.py
import json
import uuid
from Db.connection import SessionLocal
from Db.models import ContentSummary
from datetime import datetime


def store_content_summary(
    content_id: str,
    summary: str,
    key_points: list[str],
):
    session = SessionLocal()

    try:
        existing = (
            session.query(ContentSummary)
            .filter(ContentSummary.content_id == content_id)
            .first()
        )

        if existing:
            # 🔁 UPDATE existing summary
            existing.summary = summary
            existing.key_points = json.dumps(key_points)
            existing.created_at = datetime.utcnow()

        else:
            # ➕ INSERT new summary
            summary_row = ContentSummary(
                id=str(uuid.uuid4()),
                content_id=content_id,
                summary=summary,
                key_points=json.dumps(key_points),
                created_at=datetime.utcnow(),
            )
            session.add(summary_row)

        session.commit()

    except Exception as e:
        session.rollback()
        raise e

    finally:
        session.close()
