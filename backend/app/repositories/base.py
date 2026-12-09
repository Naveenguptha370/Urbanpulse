"""Base repository helper."""

from sqlalchemy.orm import Session


class BaseRepository[T]:
    """Lightweight base repository."""

    def __init__(self, db: Session, model: type[T]) -> None:
        self.db = db
        self.model = model

    def get_by_id(self, record_id: int) -> T | None:
        return self.db.get(self.model, record_id)
