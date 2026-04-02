from sqlalchemy import Column, String, Text, DateTime, UniqueConstraint, Integer, ForeignKey, Boolean
from datetime import datetime
from Db.connection import Base
import uuid

class User(Base):
    __tablename__ = "users"

    id = Column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    email = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )
    
    # Whether user is currently receiving emails
    is_active = Column(
        Boolean,
        default=False,
        nullable=False
    )

    # Whether user has verified their email
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False
    )

    # Token for email verification / re-subscribe
    verification_token = Column(
        String,
        nullable=True,
        index=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

class Content(Base):
    __tablename__ = "content"

    id = Column(String, primary_key=True)  # UUID

    guid = Column(String, unique=True, nullable=True)  # RSS GUID (IMPORTANT)
    url = Column(Text, nullable=False)

    source = Column(String, nullable=False)
    title = Column(Text, nullable=False)

    published_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("url", name="uq_content_url"),
    )

class ContentChunk(Base):
    __tablename__ = "content_chunk"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content_id = Column(String, ForeignKey("content.id", ondelete="CASCADE"), nullable=False)

    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    char_count = Column(Integer, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "content_id",
            "chunk_index",
            name="uq_content_chunk_order"
        ),
    )



class ContentSummary(Base):
    __tablename__ = "content_summary"

    id = Column(String, primary_key=True)  # UUID
    content_id = Column(
        String,
        ForeignKey("content.id", ondelete="CASCADE"),
        nullable=False
    )

    summary = Column(Text, nullable=False)
    key_points = Column(Text, nullable=False)  # JSON string

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "content_id",
            name="uq_one_summary_per_content"
        ),
    )