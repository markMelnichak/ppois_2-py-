from __future__ import annotations
from exceptions.app_exceptions import InvalidCriteriaError, InvalidRecordError
from models.delete_criteria import DeleteCriteria
from models.search_criteria import SearchCriteria
from models.tournament_record import TournamentRecord
from typing import Iterable


class TournamentRepository:
    def __init__(self) -> None:
        self._items: list[TournamentRecord] = []

    def add(self, rec: TournamentRecord) -> None:
        if not isinstance(rec, TournamentRecord):
            raise InvalidRecordError(
                "В репозиторий можно добавлять только объекты TournamentRecord."
            )
        self._items.append(rec)

    def add_many(self, items: Iterable[TournamentRecord]) -> None:
        if items is None:
            raise InvalidRecordError(
                "Коллекция записей для добавления не должна быть None."
            )

        for item in items:
            self.add(item)

    def get_all(self) -> list[TournamentRecord]:
        return list(self._items)
    # return self._items тогда внешний код получил бы доступ к
    # внутреннему списку репозитория и мог бы менять его напрямую

    def clear(self) -> None:
        self._items.clear()

    def replace_all(self, items: Iterable[TournamentRecord]) -> None:
        if items is None:
            raise InvalidRecordError(
                "Коллекция записей для замены не должна быть None."
            )

        new_items = list(items)
        for item in new_items:
            if not isinstance(item, TournamentRecord):
                raise InvalidRecordError(
                    "Все элементы коллекции должны быть объектами TournamentRecord."
                )

        self._items = new_items

    def count(self) -> int:
        return len(self._items)

    def get_sport_names(self) -> list[str]:
        vals = {item.sport_name for item in self._items}
        return sorted(vals)

    def _matches_criteria(
        self,
        item: TournamentRecord,
        crit: SearchCriteria | DeleteCriteria,
    ) -> bool:
        if not isinstance(item, TournamentRecord):
            raise InvalidRecordError(
                "Для проверки ожидается объект TournamentRecord."
            )

        if not isinstance(crit, (SearchCriteria, DeleteCriteria)):
            raise InvalidCriteriaError(
                "Ожидался объект SearchCriteria или DeleteCriteria."
            )

        if crit.name_or_date and not item.matches_name_or_date(crit.name_or_date):
            return False

        if not item.matches_sport_or_winner(crit.sport_name, crit.winner_name):
            return False

        if not item.matches_prize_range(crit.prize_low, crit.prize_high):
            return False

        if not item.matches_earnings_range(crit.earnings_low, crit.earnings_high):
            return False

        return True

    def find(self, crit: SearchCriteria) -> list[TournamentRecord]:
        if not isinstance(crit, SearchCriteria):
            raise InvalidCriteriaError("Метод find ожидает объект SearchCriteria.")

        res: list[TournamentRecord] = []

        for item in self._items:
            if self._matches_criteria(item, crit):
                res.append(item)

        return res

    def delete(self, crit: DeleteCriteria) -> int:
        if not isinstance(crit, DeleteCriteria):
            raise InvalidCriteriaError("Метод delete ожидает объект DeleteCriteria.")

        kept: list[TournamentRecord] = []
        removed = 0

        for item in self._items:
            if self._matches_criteria(item, crit):
                removed += 1
            else:
                kept.append(item)

        self._items = kept
        return removed
