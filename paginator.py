from __future__ import annotations

import math
from typing import Generic, TypeVar


T = TypeVar("T")#обобщенный тип
#    Generic[T] значит что класс работает с этим обобщенным типом
class Paginator(Generic[T]):
    def __init__(self, items: list[T] | None = None, page_size: int = 10) -> None:
        self._items: list[T] = items or []
        self._page_size = max(1, page_size)
        self._page = 1

    def set_items(self, items: list[T]) -> None:
        self._items = list(items)
        self._page = 1

    def set_page_size(self, page_size: int) -> None:
        old_start = (self._page - 1) * self._page_size
        self._page_size = max(1, page_size)
        self._page = old_start // self._page_size + 1
        if self._page > self.total_pages:
            self._page = self.total_pages

    @property
    def total_items(self) -> int:
        return len(self._items)

    @property
    def page_size(self) -> int:
        return self._page_size

    @property
    def total_pages(self) -> int:
        if not self._items:
            return 1
        return math.ceil(len(self._items) / self._page_size)#округление верх

    @property
    def current_page(self) -> int:
        return self._page

    def get_page_items(self) -> list[T]:
        start = (self._page - 1) * self._page_size
        end = start + self._page_size
        return self._items[start:end]

    def first(self) -> None:
        self._page = 1

    def last(self) -> None:
        self._page = self.total_pages

    def next(self) -> None:
        if self._page < self.total_pages:
            self._page += 1

    def prev(self) -> None:
        if self._page > 1:
            self._page -= 1

    def go_to(self, page: int) -> None:
        if page < 1:
            self._page = 1
        elif page > self.total_pages:
            self._page = self.total_pages
        else:
            self._page = page

