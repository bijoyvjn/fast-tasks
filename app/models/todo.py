from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Todo(TimestampMixin, Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="OPEN", nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reminder: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    owner: Mapped["User"] = relationship(back_populates="todos")

    __table_args__ = (
        CheckConstraint("priority BETWEEN 1 AND 5", name="ck_todos_priority_range"),
        CheckConstraint("status IN ('OPEN', 'IN_PROGRESS', 'DONE')", name="ck_todos_status"),
        Index("ix_todos_user_status_due", "user_id", "status", "due_date"),
    )
