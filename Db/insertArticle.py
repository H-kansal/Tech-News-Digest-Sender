import uuid
from typing import Optional
from datetime import datetime
from Db.connection import SessionLocal
from Db.models import Content, ContentChunk


def store_article_with_chunks(
    source: str,
    title: str,
    url: str,
    published_at: datetime,
    chunks: list[str],
    guid: Optional[str] = None,
):
    session = SessionLocal()

    try:
        # -------------------------------------------------
        # 1️⃣ FIND EXISTING CONTENT (by guid OR url)
        # -------------------------------------------------
        content = None

        if guid:
            content = (
                session.query(Content)
                .filter(Content.guid == guid)
                .first()
            )

        if not content:
            content = (
                session.query(Content)
                .filter(Content.url == url)
                .first()
            )

        # -------------------------------------------------
        # 2️⃣ CREATE CONTENT IF NOT FOUND
        # -------------------------------------------------
        if not content:
            content = Content(
                id=str(uuid.uuid4()),
                guid=guid,
                source=source,
                title=title,
                url=url,
                published_at=published_at,
                created_at=datetime.utcnow(),
            )
            session.add(content)
            session.flush()  # ensures content.id is available

        # -------------------------------------------------
        # 3️⃣ DELETE OLD CHUNKS (VERY IMPORTANT)
        # -------------------------------------------------
        session.query(ContentChunk).filter(
            ContentChunk.content_id == content.id
        ).delete()

        # -------------------------------------------------
        # 4️⃣ INSERT NEW CHUNKS
        # -------------------------------------------------
        for idx, chunk in enumerate(chunks):
            chunk_row = ContentChunk(
                content_id=content.id,
                chunk_index=idx,
                text=chunk,
                char_count=len(chunk),
                created_at=datetime.utcnow(),
            )
            session.add(chunk_row)

        # -------------------------------------------------
        # 5️⃣ COMMIT TRANSACTION
        # -------------------------------------------------
        session.commit()

    except Exception as e:
        session.rollback()
        raise e

    finally:
        session.close()

    return content
