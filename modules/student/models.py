from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from common.timestamp import TimestampMixin
from db.base import Base


class Student(TimestampMixin, Base):
    """Represents a student and its associated attendance records and classes"""

    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    # Soft deletion status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    attendances: Mapped[list["Attendance"]] = relationship(back_populates="student", passive_deletes="all")
    classes: Mapped[list["Class"]] = relationship(
        secondary="class_students", back_populates="students"
    )
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"), nullable=False, index=True
    )
    department: Mapped["Department"] = relationship(back_populates="students")