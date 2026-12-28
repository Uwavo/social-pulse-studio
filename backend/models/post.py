import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Boolean, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base

STATUS_CHOICES = ("draft", "scheduled", "published", "failed", "evergreen", "ready")


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    account_ids: Mapped[str] = mapped_column(Text, default="")  # comma-separated
    content: Mapped[str] = mapped_column(Text, default="")
    platform_overrides: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    media_paths: Mapped[str] = mapped_column(Text, default="")  # comma-separated
    status: Mapped[str] = mapped_column(String(20), default="draft")
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    published_url: Mapped[str] = mapped_column(String(1000), default="")
    publish_error: Mapped[str] = mapped_column(Text, default="")
    evergreen: Mapped[bool] = mapped_column(Boolean, default=False)
    evergreen_interval_days: Mapped[int] = mapped_column(Integer, default=7)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
