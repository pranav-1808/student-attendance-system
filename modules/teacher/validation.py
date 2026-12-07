from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from common.schemas import SortingParams
from common.validation import validate_sorting, validate_unique_email
from modules.department.validation import validate_department_exists
from modules.teacher.models import Teacher
from modules.teacher.schemas import TeacherCreate, TeacherUpdate
from modules.teacher.services import get_teacher


async def validate_create_teacher(
    teacher: TeacherCreate,
    db: AsyncSession,
):
    """Validate teacher creation request."""

    await validate_department_exists(db, teacher.department_id)

    existing_teacher = await validate_unique_email(
        Teacher,
        teacher.email,
        db,
    )

    if existing_teacher is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )


async def validate_update_teacher(
    teacher_id: int,
    teacher: TeacherUpdate,
    db: AsyncSession,
):
    """Validate a teacher update and ensure the email remains unique."""

    existing_teacher = await validate_teacher_exists(teacher_id, db)

    if teacher.email is not None:
        existing_email = await validate_unique_email(
            Teacher,
            teacher.email,
            db,
            teacher_id,
        )

        if existing_email is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered to another teacher",
            )

    if teacher.department_id is not None:
        await validate_department_exists(
            db,
            teacher.department_id,
        )

    return existing_teacher


async def validate_teacher_exists(
    teacher_id: int,
    db: AsyncSession,
):
    """Retrieve a teacher by ID or raise a 404 error if not found."""

    teacher = await get_teacher(teacher_id, db)

    if teacher is None or not teacher.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found",
        )

    return teacher

def validate_teacher_sorting(sorting: SortingParams):
    """Validate sorting parameters for teacher records."""

    validate_sorting(
        sort_by=sorting.sort_by,
        model=Teacher,
    )