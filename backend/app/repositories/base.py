"""Base repository helper."""

from typing import Generic, TypeVar
from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """Lightweight base repository."""

    def __init__(self, db: Session, model: type[T]) -> None:
        self.db = db
        self.model = model

    def get_by_id(self, record_id: int) -> T | None:
        return self.db.get(self.model, record_id)
