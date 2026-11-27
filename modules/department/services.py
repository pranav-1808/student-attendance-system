
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.pagination import PaginationParams, get_paginated_results
from common.schemas import SortingParams
from common.sorting import apply_sorting
from modules.department.models import Department


async def create_department(
    db: AsyncSession, name: str
) -> Department:
    """Create a department."""

    department = Department(name=name)

    db.add(department)
    await db.commit()
    await db.refresh(department)

    return department


async def get_departments(
    db: AsyncSession,
    sorting: SortingParams,
    pagination: PaginationParams,
):
    """Retrieve departments with sorting and pagination metadata."""

    query = select(Department)

    query = apply_sorting(
        query=query,
        model=Department,
        sort_by=sorting.sort_by,
        sort_order=sorting.sort_order,
    )

    return await get_paginated_results(
        query=query,
        db=db,
        pagination=pagination,
    )


async def get_department_by_id(
    db: AsyncSession, department_id: int
) -> Department | None:
    """Retrieve a department by ID."""

    result = await db.execute(
        select(Department).where(Department.id == department_id)
    )

    return result.scalar_one_or_none()


async def update_department(
    db: AsyncSession, department: Department, name: str
) -> Department:
    """Update a department."""

    department.name = name

    await db.commit()
    await db.refresh(department)

    return department


async def delete_department(
    db: AsyncSession, department: Department
) -> None:
    """Delete a department."""

    await db.delete(department)
    await db.commit()
