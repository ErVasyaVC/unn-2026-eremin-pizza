from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Order:
    pizza: str | None = None
    size: str | None = None


class OrderStorage(Protocol):
    def get(self, user_id: int) -> Order | None: ...

    def save(self, user_id: int, order: Order) -> None: ...

    def delete(self, user_id: int) -> None: ...
