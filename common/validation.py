from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.constants import DAYS_OF_WEEK

SENSITIVE_COLUMNS = {
    "password",
    "hashed_password",
    "access_token",
    "refresh_token",
    "secret_key",
}


async def validate_unique_email(
    model, email: str, db: AsyncSession, record_id: int | None = None
):
    result = await db.execute(select(model).where(model.email == email))

    record = result.scalar_one_or_none()

    if record is None or (record_id is not None and record.id == record_id):
        return None

    return record


def validate_day(day: str):
    day = day.capitalize()

    if day not in DAYS_OF_WEEK:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid day",
        )

    return day

def validate_sorting(sort_by: str, model):
    """Validate sorting against model columns, excluding sensitive fields."""

    available_columns = {
        column.name for column in model.__table__.columns
    }

    allowed_columns = available_columns - SENSITIVE_COLUMNS

    if sort_by not in allowed_columns:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sorting by '{sort_by}' is not allowed.",
        )