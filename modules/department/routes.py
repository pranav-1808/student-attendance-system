
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from common.pagination import PaginationParams, get_pagination_params
from common.schemas import PaginatedResponse, SortingParams
from db.session import get_db
from modules.department.schemas import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
)
from modules.department.services import (
    create_department,
    delete_department,
    get_departments,
    update_department,
)
from modules.department.validation import (
    validate_department_deletion,
    validate_department_exists,
    validate_department_name,
    validate_department_sorting,
)

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("/", response_model=DepartmentResponse)
async def create_department_route(
    department: DepartmentCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a department after validating its name."""
    await validate_department_name(db, department.name)
    return await create_department(db, department.name)


@router.get("/", response_model=PaginatedResponse[DepartmentResponse])
async def get_departments_route(
    sorting: SortingParams = Depends(),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve departments with sorting and pagination."""

    validate_department_sorting(sorting)

    return await get_departments(
        db=db,
        sorting=sorting,
        pagination=pagination,
    )


@router.get("/{department_id}", response_model=DepartmentResponse)
async def get_department_route(
    department_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve a department by ID."""
    return await validate_department_exists(db, department_id)


@router.put("/{department_id}", response_model=DepartmentResponse)
async def update_department_route(
    department_id: int,
    updated_department: DepartmentUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a department after validating its existence and name."""
    department = await validate_department_exists(db, department_id)

    if updated_department.name is not None:
        await validate_department_name(
            db,
            updated_department.name,
            department_id,
        )
        return await update_department(db, department, updated_department.name)

    return department


@router.delete("/{department_id}")
async def delete_department_route(
    department_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a department after validating its dependencies."""

    department = await validate_department_deletion(db, department_id)
    await delete_department(db, department)

    return {"message": "Department deleted successfully"}
