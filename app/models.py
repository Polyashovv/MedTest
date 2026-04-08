from datetime import date

from sqlalchemy import Date, Integer, String, JSON
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1024), nullable=False, default="")
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    recurrence: Mapped[dict] = mapped_column(JSON, nullable=False)
