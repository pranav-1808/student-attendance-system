from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from common.timestamp import TimestampMixin
from db.base import Base


class Department(TimestampMixin, Base):
    """Represents a department and its associated students and teachers."""

    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    students: Mapped[list["Student"]] = relationship(back_populates="department", passive_deletes="all")
    teachers: Mapped[list["Teacher"]] = relationship(back_populates="department", passive_deletes="all")
