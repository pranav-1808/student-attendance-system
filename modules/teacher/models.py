from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from common.timestamp import TimestampMixin
from db.base import Base


class Teacher(TimestampMixin, Base):
    """Represent a teacher and their associated timetable entries."""

    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    
    timetables: Mapped[list["Timetable"]] = relationship(
        back_populates="teacher",
        passive_deletes="all",
    )
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"), nullable=False, index=True
    )
    department: Mapped["Department"] = relationship(back_populates="teachers")
