from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.schemas import SortingParams
from common.validation import validate_sorting
from modules.classroom.models import Class, class_students
from modules.classroom.services import get_class
from modules.student.models import Student
from modules.student.validation import validate_student_exists
from modules.timetable.models import Timetable


async def validate_class_name(name: str, db: AsyncSession, class_id: int | None = None):
    """Check wether a class name is already used by another class"""
    result = await db.execute(select(Class).where(Class.name == name))
    existing_class = result.scalar_one_or_none()
    if existing_class is None or existing_class.id == class_id:
        return
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail="Class name already exists"
    )


async def get_student_class_relationship(
    classroom: Class, student: Student, db: AsyncSession
):
    """Retrieve the association with student and class, if exists"""
    result = await db.execute(
        select(class_students.c.class_id).where(
            class_students.c.class_id == classroom.id,
            class_students.c.student_id == student.id,
        )
    )

    return result.scalar_one_or_none()


async def validate_class_exists(class_id: int, db: AsyncSession):
    """Checks if a class exists by ID and raise error when not found"""
    classroom = await get_class(class_id, db)

    if classroom is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Class not found"
        )

    return classroom


async def validate_update_class(class_id: int, name: str, db: AsyncSession):
    """Validate the class exists and its updated name is unique"""
    classroom = await validate_class_exists(class_id, db)
    await validate_class_name(name, db, class_id)
    return classroom

async def validate_delete_class(class_id: int, db: AsyncSession):
    """Prevent deleting a class that has timetable entries."""

    classroom = await validate_class_exists(class_id, db)

    result = await db.execute(
        select(Timetable.id).where(Timetable.class_id == class_id).limit(1)
    )

    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete a class that has timetable entries",
        )

    return classroom


async def validate_remove_student(class_id: int, student_id: int, db: AsyncSession):
    """Validate the class and student exists and are associated"""
    classroom = await validate_class_exists(class_id, db)
    student = await validate_student_exists(student_id, db)
    relationship = await get_student_class_relationship(classroom, student, db)

    if relationship is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student is not in this class",
        )

    return classroom, student


async def validate_add_student(class_id: int, student_id: int, db: AsyncSession):
    """Validate that class and student exists ,and are not already associated"""
    classroom = await validate_class_exists(class_id, db)
    student = await validate_student_exists(student_id, db)
    relationship = await get_student_class_relationship(classroom, student, db)

    if relationship is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student is already in the class",
        )

    return classroom, student

def validate_class_sorting(sorting: SortingParams):
    """Validate sorting parameters for classroom records."""

    validate_sorting(
        sort_by=sorting.sort_by,
        model=Class,
    )