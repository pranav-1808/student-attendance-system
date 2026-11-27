from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.pagination import PaginationParams, get_paginated_results
from common.schemas import SortingParams
from common.sorting import apply_sorting
from modules.teacher.models import Teacher
from modules.teacher.schemas import TeacherCreate, TeacherUpdate


async def create_teacher(teacher: TeacherCreate, db: AsyncSession):
    """Create a teacher and save the record to the database."""
    new_teacher = Teacher(**teacher.model_dump())
    db.add(new_teacher)
    await db.commit()
    await db.refresh(new_teacher)

    return new_teacher


async def get_teachers(
    filters: dict,
    sorting: SortingParams,
    db: AsyncSession,
    pagination: PaginationParams,
):
    """Retrieve teachers matching filters, sorting and pagination."""
    query = select(Teacher).where(Teacher.is_active.is_(True))

    for field, value in filters.items():
        if field in ("name", "email"):
            query = query.where(
                getattr(Teacher, field).ilike(f"%{value}%")
            )
        elif hasattr(Teacher, field):
            query = query.where(getattr(Teacher, field) == value)

    query = apply_sorting(
        query=query,
        model=Teacher,
        sort_by=sorting.sort_by,
        sort_order=sorting.sort_order,
    )

    return await get_paginated_results(
        query=query,
        db=db,
        pagination=pagination,
    )


async def get_teacher(teacher_id: int, db: AsyncSession):
    """Retrieve a teacher by ID, or return None if not found."""
    result = await db.execute(select(Teacher).where(Teacher.id == teacher_id))
    teacher = result.scalar_one_or_none()
    return teacher


async def update_teacher(
    teacher: Teacher, updated_teacher: TeacherUpdate, db: AsyncSession
):
    """Update a teacher's fields and save the changes to the database."""
    updated_data = updated_teacher.model_dump(exclude_unset=True)

    for field, value in updated_data.items():
        setattr(teacher, field, value)

    await db.commit()
    await db.refresh(teacher)
    return teacher


async def delete_teacher(teacher: Teacher, db: AsyncSession):
    """Soft delete a teacher while preserving historical timetable records."""
    teacher.is_active = False
    await db.commit()
    await db.refresh(teacher)
    return teacher
