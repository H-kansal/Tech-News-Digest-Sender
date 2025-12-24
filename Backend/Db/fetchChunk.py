# db_helpers.py
from sqlalchemy.orm import Session
from Db.models import Content, ContentChunk

def fetch_content_by_guid(db: Session, guid: str) -> Content | None:
    return db.query(Content).filter(Content.guid == guid).first()



def fetch_preview_chunks(
    db: Session,
    guid: str,
    limit: int = 2
) -> list[str]:
    """
    Fetch first N chunks for a content item.
    Used ONLY for DecideNode preview.
    """

    # 1️⃣ Find content by GUID
    content = (
        db.query(Content)
        .filter(Content.guid == guid)
        .first()
    )

    if not content:
        return []

    # 2️⃣ Fetch chunks by content_id (CORRECT)
    rows = (
        db.query(ContentChunk.text)
        .filter(ContentChunk.content_id == content.id)
        .order_by(ContentChunk.chunk_index)
        .limit(limit)
        .all()
    )

    return [r[0] for r in rows]

# db_helpers.py
def fetch_all_chunks_for_digest(
    db: Session,
    content_id: str
) -> list[str]:
    """
    Fetch ALL chunks for a content item, ordered.
    Used for final digest generation.
    """

    rows = (
        db.query(ContentChunk.text)
        .filter(ContentChunk.content_id == content_id)
        .order_by(ContentChunk.chunk_index)
        .all()
    )

    return [r[0] for r in rows]
