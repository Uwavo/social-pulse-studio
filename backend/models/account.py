import uuid
from sqlalchemy import String, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base

PLATFORMS = ("x", "instagram", "tiktok", "linkedin", "facebook", "youtube", "threads", "bluesky")
CONNECTION_MODES = ("api", "browser")


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    platform: Mapped[str] = mapped_column(String(20))
    display_name: Mapped[str] = mapped_column(String(100))
    username: Mapped[str] = mapped_column(String(100), default="")
    connection_mode: Mapped[str] = mapped_column(String(10), default="browser")
    api_credentials_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str] = mapped_column(String(500), default="")
    active: Mapped[bool] = mapped_column(default=True)
    launch_mode: Mapped[str] = mapped_column(String(20), default="isolated")
