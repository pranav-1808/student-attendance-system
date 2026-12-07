from typing import Generic, Literal, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response for list endpoints."""

    total_records: int
    total_pages: int
    current_page: int
    rows_count: int
    data: list[T]


class SortingParams(BaseModel):
    """Validate common sorting parameters."""

    sort_by: str = "id"
    sort_order: Literal["asc", "desc"] = "asc"