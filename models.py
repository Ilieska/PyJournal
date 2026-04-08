from sqlalchemy import String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship
from datetime import UTC, datetime


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"

    user_id: Mapped[int] = mapped_column(primary_key=True)
    user_name: Mapped[str] = mapped_column(String(30), nullable=False)
    user_email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    user_password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    journals: Mapped[list["Journal"]] = relationship(back_populates="user")


class Journal(Base):
    __tablename__ = "journals"

    journal_id: Mapped[int] = mapped_column(primary_key=True)
    journal: Mapped[str] = mapped_column(Text, nullable=False)
    journal_timestamp: Mapped[datetime] = mapped_column(default=datetime.now(UTC), nullable=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user_account.user_id"), nullable=False
    )
    user: Mapped["User"] = relationship(back_populates="journals")
