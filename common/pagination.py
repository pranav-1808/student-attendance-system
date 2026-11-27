
"""Shared pagination utilities for list endpoints."""

from dataclasses import dataclass
from math import ceil

from fastapi import Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select


@dataclass(frozen=True)
class PaginationParams:
    """Store validated pagination parameters."""

    page: int = 1
    page_size: int = 10


@dataclass
class PaginatedResponse:
    """Store paginated records and their metadata."""

    total_records: int
    total_pages: int
    current_page: int
    rows_count: int
    data: list


def get_pagination_params(
    page: int = Query(default=1, gt=0),
    page_size: int = Query(default=10, gt=0, le=100),
) -> PaginationParams:
    """Validate and return pagination parameters."""

    return PaginationParams(page=page, page_size=page_size)


def apply_pagination(
    query: Select,
    pagination: PaginationParams,
) -> Select:
    """Apply pagination to a SQLAlchemy SELECT query."""

    offset = (pagination.page - 1) * pagination.page_size
    return query.offset(offset).limit(pagination.page_size)


async def get_paginated_results(
    query: Select,
    db: AsyncSession,
    pagination: PaginationParams,
) -> PaginatedResponse:
    """Retrieve paginated results and calculate pagination metadata."""

    count_query = select(func.count()).select_from(
        query.order_by(None).subquery()
    )

    count_result = await db.execute(count_query)
    total_records = count_result.scalar_one()

    paginated_query = apply_pagination(query, pagination)

    result = await db.execute(paginated_query)
    records = result.scalars().all()

    total_pages = ceil(total_records / pagination.page_size)

    return PaginatedResponse(
        total_records=total_records,
        total_pages=total_pages,
        current_page=pagination.page,
        rows_count=len(records),
        data=records,
    )