from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel


T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """Format commun des listes paginées dans Swagger."""

    items: list[T]
    total: int
    page: int
    size: int
    total_pages: int


class PaginationParams:

    def __init__(
        self,
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=100)
    ):
        self.page = page
        self.size = size

    @property
    def offset(self):
        return (self.page - 1) * self.size


def paginate(items: list, total: int, page: int, size: int):

    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "total_pages": (total + size - 1) // size
    }
