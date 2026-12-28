from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


class Profile(Base):
    __tablename__ = "profile"

    id: Mapped[int] = mapped_column(primary_key=True, default=1)
    display_name: Mapped[str] = mapped_column(String(100), default="")
    studio_handle: Mapped[str] = mapped_column(String(50), default="Uwavo")
    bio: Mapped[str] = mapped_column(Text, default="")
    timezone: Mapped[str] = mapped_column(String(50), default="Europe/London")
    default_niche: Mapped[str] = mapped_column(String(100), default="")
