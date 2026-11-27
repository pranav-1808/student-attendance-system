from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from common.timestamp import TimestampMixin
from db.base import Base


class Timetable(TimestampMixin, Base):
    """Represents a timetable entry linking a teacher, class, subject and period"""

    __tablename__ = "timetable"

    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"),nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"),nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String(100),nullable=False)
    day: Mapped[str] = mapped_column(String(20),nullable=False)
    period: Mapped[int] = mapped_column(nullable=False)
    teacher: Mapped["Teacher"] = relationship(back_populates="timetables")

    classroom: Mapped["Class"] = relationship(
        back_populates="timetables"
    )

    attendances: Mapped[list["Attendance"]] = relationship(
        back_populates="timetable",
        passive_deletes="all",
    )
