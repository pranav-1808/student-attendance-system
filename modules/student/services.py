from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.pagination import PaginationParams, get_paginated_results
from common.schemas import SortingParams
from common.sorting import apply_sorting
from modules.student.models import Student
from modules.student.schemas import StudentCreate, StudentUpdate


async def create_student(student: StudentCreate, db: AsyncSession):
    """Create a student and save the record to the database."""
    new_student = Student(**student.model_dump())

    db.add(new_student)
    await db.commit()
    await db.refresh(new_student)
    return new_student


async def get_students(
    filters: dict,
    sorting: SortingParams,
    db: AsyncSession,
    pagination: PaginationParams,
):
    """Retrieve students matching filters, sorting and pagination."""
    query = select(Student).where(Student.is_active.is_(True))

    # Apply filters
    for field, value in filters.items():
        if field in ("name", "email"):
            query = query.where(
                getattr(Student, field).ilike(f"%{value}%")
            )
        elif hasattr(Student, field):
            query = query.where(getattr(Student, field) == value)

    # Apply sorting
    query = apply_sorting(
        query=query,
        model=Student,
        sort_by=sorting.sort_by,
        sort_order=sorting.sort_order,
    )

    # Apply pagination and execute query
    return await get_paginated_results(
        query=query,
        db=db,
        pagination=pagination,
    )

async def get_student(student_id: int, db: AsyncSession):
    """Retrieve a student by ID, or return None if not found."""
    result = await db.execute(select(Student).where(Student.id == student_id))
    return result.scalar_one_or_none()


async def update_student(
    student: Student, updated_student: StudentUpdate, db: AsyncSession
):
    """Update a student's fields and save the changes to the database."""
    updated_data = updated_student.model_dump(exclude_unset=True)

    for field, value in updated_data.items():
        setattr(student, field, value)

    await db.commit()
    await db.refresh(student)
    return student


async def delete_student(student: Student, db: AsyncSession):
    """Soft delete a student while preserving historical records."""
    student.is_active = False
    await db.commit()
    await db.refresh(student)
    return student
