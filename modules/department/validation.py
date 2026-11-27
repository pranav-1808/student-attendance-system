from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.schemas import SortingParams
from common.validation import validate_sorting
from modules.department.models import Department
from modules.student.models import Student
from modules.teacher.models import Teacher


async def validate_department_name(
    db: AsyncSession,
    name: str,
    department_id: int | None = None,
) -> None:
    """Validate that a department name is unique."""

    result = await db.execute(
        select(Department).where(Department.name == name)
    )

    existing_department = result.scalar_one_or_none()

    if existing_department is None or (
        department_id is not None and existing_department.id == department_id
    ):
        return

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Department name already exists",
    )


async def validate_department_exists(
    db: AsyncSession, department_id: int
) -> Department:
    """Validate that a department exists."""

    result = await db.execute(
        select(Department).where(Department.id == department_id)
    )

    department = result.scalar_one_or_none()

    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        )

    return department


async def validate_department_deletion(
    db: AsyncSession,
    department_id: int,
) -> Department:
    """Prevent deletion if students or teachers belong to the department."""

    department = await validate_department_exists(db, department_id)

    student_result = await db.execute(
        select(Student.id)
        .where(Student.department_id == department_id)
        .limit(1)
    )

    if student_result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete department: students are assigned to it.",
        )

    teacher_result = await db.execute(
        select(Teacher.id)
        .where(Teacher.department_id == department_id)
        .limit(1)
    )

    if teacher_result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete department: teachers are assigned to it.",
        )

    return department

def validate_department_sorting(sorting: SortingParams):
    """Validate sorting parameters for department records."""

    validate_sorting(
        sort_by=sorting.sort_by,
        model=Department,
    )
