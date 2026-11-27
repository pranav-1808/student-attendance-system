
from sqlalchemy import asc, desc
from sqlalchemy.sql import Select


def apply_sorting(
    query: Select,
    model,
    sort_by: str,
    sort_order: str,
) -> Select:
    """Apply sorting to a SQLAlchemy query."""

    column = getattr(model, sort_by)

    if sort_order == "desc":
        return query.order_by(desc(column))

    return query.order_by(asc(column))
