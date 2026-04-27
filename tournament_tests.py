from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from exceptions.app_exceptions import ValidationError
from models.delete_criteria import DeleteCriteria
from models.paginator import Paginator
from models.repository import TournamentRepository
from models.search_criteria import SearchCriteria
from models.tournament_record import TournamentRecord
from services.validator import Validator
from services.xml_dom_writer import XmlDomWriter
from services.xml_sax_reader import XmlSaxReader
from views.delete_dialog import DeleteDialog
from views.main_window import MainWindow
from views.pagination_widget import PaginationWidget
from views.record_dialog import RecordDialog
from views.search_dialog import SearchDialog


@pytest.fixture(scope="session")
def app() -> QApplication:
    instance = QApplication.instance()

    if instance is not None:
        return instance

    return QApplication([])


def make_record(
    tournament_name: str = "Wimbledon",
    held_on: datetime | None = None,
    sport_name: str = "Теннис",
    winner_fullname: str = "Novak Djokovic",
    prize_amount: float = 1000.0,
) -> TournamentRecord:
    return TournamentRecord(
        tournament_name=tournament_name,
        held_on=held_on or datetime(2025, 7, 14),
        sport_name=sport_name,
        winner_fullname=winner_fullname,
        prize_amount=prize_amount,
    )


def test_tournament_record_calculates_winner_earnings() -> None:
    record = make_record(prize_amount=1000.0)

    assert record.tournament_name == "Wimbledon"
    assert record.sport_name == "Теннис"
    assert record.winner_fullname == "Novak Djokovic"
    assert record.prize_amount == 1000.0
    assert record.winner_earnings == pytest.approx(600.0)


def test_validator_accepts_correct_record() -> None:
    Validator.validate_record(
        tournament_name="Wimbledon",
        held_on=datetime(2025, 7, 14),
        sport_name="Теннис",
        winner_full_name="Novak Djokovic",
        prize_amount=1000.0,
    )


def test_validator_rejects_empty_tournament_name() -> None:
    with pytest.raises(ValidationError):
        Validator.validate_record(
            tournament_name="   ",
            held_on=datetime(2025, 7, 14),
            sport_name="Теннис",
            winner_full_name="Novak Djokovic",
            prize_amount=1000.0,
        )


def test_validator_rejects_empty_sport_name() -> None:
    with pytest.raises(ValidationError):
        Validator.validate_record(
            tournament_name="Wimbledon",
            held_on=datetime(2025, 7, 14),
            sport_name="   ",
            winner_full_name="Novak Djokovic",
            prize_amount=1000.0,
        )


def test_validator_rejects_empty_winner_name() -> None:
    with pytest.raises(ValidationError):
        Validator.validate_record(
            tournament_name="Wimbledon",
            held_on=datetime(2025, 7, 14),
            sport_name="Теннис",
            winner_full_name="   ",
            prize_amount=1000.0,
        )


def test_validator_rejects_negative_prize_amount() -> None:
    with pytest.raises(ValidationError):
        Validator.validate_record(
            tournament_name="Wimbledon",
            held_on=datetime(2025, 7, 14),
            sport_name="Теннис",
            winner_full_name="Novak Djokovic",
            prize_amount=-1.0,
        )


def test_validator_accepts_xml_file_path(tmp_path: Path) -> None:
    path = tmp_path / "records.xml"
    path.write_text("<tournaments />", encoding="utf-8")

    Validator.validate_file_path(str(path))


def test_validator_rejects_empty_file_path() -> None:
    with pytest.raises(ValidationError):
        Validator.validate_file_path("")


def test_paginator_empty_state() -> None:
    paginator: Paginator[TournamentRecord] = Paginator()

    assert paginator.total_items == 0
    assert paginator.total_pages == 1
    assert paginator.current_page == 1
    assert paginator.get_page_items() == []


def test_paginator_splits_items_by_pages() -> None:
    items = [make_record(tournament_name=f"Tournament {i}") for i in range(25)]
    paginator: Paginator[TournamentRecord] = Paginator(items, page_size=10)

    assert paginator.total_items == 25
    assert paginator.total_pages == 3
    assert len(paginator.get_page_items()) == 10

    paginator.next()
    assert paginator.current_page == 2
    assert paginator.get_page_items()[0].tournament_name == "Tournament 10"

    paginator.last()
    assert paginator.current_page == 3
    assert len(paginator.get_page_items()) == 5

    paginator.prev()
    assert paginator.current_page == 2

    paginator.first()
    assert paginator.current_page == 1


def test_paginator_go_to_limits_page_number() -> None:
    items = [make_record(tournament_name=f"Tournament {i}") for i in range(3)]
    paginator: Paginator[TournamentRecord] = Paginator(items, page_size=2)

    paginator.go_to(100)
    assert paginator.current_page == 2

    paginator.go_to(-10)
    assert paginator.current_page == 1


def test_paginator_set_page_size_keeps_valid_page() -> None:
    items = [make_record(tournament_name=f"Tournament {i}") for i in range(25)]
    paginator: Paginator[TournamentRecord] = Paginator(items, page_size=10)

    paginator.go_to(3)
    paginator.set_page_size(20)

    assert paginator.page_size == 20
    assert paginator.current_page == 2
    assert paginator.total_pages == 2


def test_paginator_set_items_replaces_items_and_resets_page() -> None:
    paginator: Paginator[TournamentRecord] = Paginator(
        [make_record(tournament_name="Old 1"), make_record(tournament_name="Old 2")],
        page_size=1,
    )
    paginator.next()

    paginator.set_items([make_record(tournament_name="New")])

    assert paginator.current_page == 1
    assert paginator.total_items == 1
    assert paginator.get_page_items()[0].tournament_name == "New"


def test_repository_add_get_all_and_count() -> None:
    repository = TournamentRepository()
    record = make_record()

    repository.add(record)
    records = repository.get_all()

    assert repository.count() == 1
    assert records == [record]
    assert records is not repository._items


def test_repository_replace_all_and_clear() -> None:
    repository = TournamentRepository()
    repository.add(make_record(tournament_name="Old"))

    repository.replace_all([make_record(tournament_name="New")])
    assert repository.count() == 1
    assert repository.get_all()[0].tournament_name == "New"

    repository.clear()
    assert repository.count() == 0
    assert repository.get_all() == []


def test_repository_get_sport_names_returns_unique_values() -> None:
    repository = TournamentRepository()
    repository.add(make_record(sport_name="Теннис"))
    repository.add(make_record(sport_name="Футбол"))
    repository.add(make_record(sport_name="Теннис"))

    assert set(repository.get_sport_names()) == {"Теннис", "Футбол"}


def test_repository_find_by_tournament_name() -> None:
    repository = TournamentRepository()
    repository.add(make_record(tournament_name="Wimbledon"))
    repository.add(make_record(tournament_name="US Open"))

    criteria = SearchCriteria(name_or_date="wim")
    records = repository.find(criteria)

    assert len(records) == 1
    assert records[0].tournament_name == "Wimbledon"


def test_repository_find_by_date() -> None:
    repository = TournamentRepository()
    repository.add(make_record(tournament_name="Wimbledon", held_on=datetime(2025, 7, 14)))
    repository.add(make_record(tournament_name="US Open", held_on=datetime(2025, 9, 1)))

    criteria = SearchCriteria(name_or_date="2025-07-14")
    records = repository.find(criteria)

    assert len(records) == 1
    assert records[0].tournament_name == "Wimbledon"


def test_repository_find_by_sport_winner_and_ranges() -> None:
    repository = TournamentRepository()
    repository.add(
        make_record(
            tournament_name="Wimbledon",
            sport_name="Теннис",
            winner_fullname="Novak Djokovic",
            prize_amount=1000.0,
        )
    )
    repository.add(
        make_record(
            tournament_name="World Cup",
            sport_name="Футбол",
            winner_fullname="Lionel Messi",
            prize_amount=5000.0,
        )
    )

    criteria = SearchCriteria(
        sport_name="Теннис",
        winner_name="novak",
        prize_low=500.0,
        prize_high=1500.0,
        earnings_low=500.0,
        earnings_high=700.0,
    )
    records = repository.find(criteria)

    assert len(records) == 1
    assert records[0].tournament_name == "Wimbledon"


def test_repository_delete_by_criteria() -> None:
    repository = TournamentRepository()
    repository.add(make_record(tournament_name="Wimbledon", sport_name="Теннис"))
    repository.add(make_record(tournament_name="World Cup", sport_name="Футбол"))

    criteria = DeleteCriteria(sport_name="Теннис")
    removed_count = repository.delete(criteria)

    assert removed_count == 1
    assert repository.count() == 1
    assert repository.get_all()[0].tournament_name == "World Cup"


def test_xml_writer_and_sax_reader_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "records.xml"
    records = [
        make_record(
            tournament_name="Wimbledon",
            held_on=datetime(2025, 7, 14),
            sport_name="Теннис",
            winner_fullname="Novak Djokovic",
            prize_amount=1000.0,
        )
    ]

    XmlDomWriter().save(str(path), records)
    loaded_records = XmlSaxReader().load(str(path))

    assert len(loaded_records) == 1
    assert loaded_records[0].tournament_name == "Wimbledon"
    assert loaded_records[0].sport_name == "Теннис"
    assert loaded_records[0].winner_fullname == "Novak Djokovic"
    assert loaded_records[0].prize_amount == pytest.approx(1000.0)


def test_pagination_widget_updates_label_and_buttons(app: QApplication) -> None:
    widget = PaginationWidget()

    widget.update_info(current_page=1, total_pages=3, total_items=25)
    assert widget.info_label.text() == "Страница 1 из 3 | Записей: 25"
    assert not widget.first_button.isEnabled()
    assert not widget.prev_button.isEnabled()
    assert widget.next_button.isEnabled()
    assert widget.last_button.isEnabled()

    widget.update_info(current_page=3, total_pages=3, total_items=25)
    assert widget.first_button.isEnabled()
    assert widget.prev_button.isEnabled()
    assert not widget.next_button.isEnabled()
    assert not widget.last_button.isEnabled()


def test_pagination_widget_emits_page_size_changed(app: QApplication) -> None:
    widget = PaginationWidget()
    emitted_values: list[int] = []

    widget.page_size_changed.connect(emitted_values.append)
    widget.page_size_box.setCurrentText("20")

    assert emitted_values[-1] == 20


def test_main_window_shows_records_and_pagination(app: QApplication) -> None:
    window = MainWindow()
    records = [make_record(tournament_name="Wimbledon")]

    window.show_records(records)
    window.update_pagination_info(current_page=1, total_pages=1, total_items=1)

    assert window.table.rowCount() == 1
    assert window.table.item(0, 0).text() == "Wimbledon"
    assert window.pagination.info_label.text() == "Страница 1 из 1 | Записей: 1"


def test_record_dialog_get_data(app: QApplication) -> None:
    dialog = RecordDialog()

    dialog.tournament_name_edit.setText("Wimbledon")
    dialog.sport_name_edit.setText("Теннис")
    dialog.winner_full_name_edit.setText("Novak Djokovic")
    dialog.prize_amount_edit.setValue(1000.0)

    tournament_name, held_on, sport_name, winner_name, prize_amount = dialog.get_data()

    assert tournament_name == "Wimbledon"
    assert sport_name == "Теннис"
    assert winner_name == "Novak Djokovic"
    assert prize_amount == pytest.approx(1000.0)
    assert held_on.year >= 2000


def test_search_dialog_get_criteria_and_show_records(app: QApplication) -> None:
    dialog = SearchDialog(sport_names=["Теннис", "Футбол"])

    dialog.name_or_date_edit.setText("Wimbledon")
    dialog.sport_name_box.setCurrentText("Теннис")
    dialog.winner_name_edit.setText("Novak")
    dialog.prize_low_edit.setValue(100.0)
    dialog.prize_high_edit.setValue(2000.0)
    dialog.earnings_low_edit.setValue(-1.0)
    dialog.earnings_high_edit.setValue(1800.0)

    criteria = dialog.get_criteria()
    dialog.show_records([make_record(tournament_name="Wimbledon")])
    dialog.update_pagination_info(current_page=1, total_pages=1, total_items=1)

    assert criteria.name_or_date == "Wimbledon"
    assert criteria.sport_name == "Теннис"
    assert criteria.winner_name == "Novak"
    assert criteria.prize_low == pytest.approx(100.0)
    assert criteria.prize_high == pytest.approx(2000.0)
    assert criteria.earnings_low is None
    assert criteria.earnings_high == pytest.approx(1800.0)
    assert dialog.table.rowCount() == 1


def test_delete_dialog_get_criteria(app: QApplication) -> None:
    dialog = DeleteDialog(sport_names=["Теннис", "Футбол"])

    dialog.name_or_date_edit.setText("Wimbledon")
    dialog.sport_name_box.setCurrentText("Теннис")
    dialog.winner_name_edit.setText("Novak")
    dialog.prize_low_edit.setValue(-1.0)
    dialog.prize_high_edit.setValue(2000.0)

    criteria = dialog.get_criteria()

    assert criteria.name_or_date == "Wimbledon"
    assert criteria.sport_name == "Теннис"
    assert criteria.winner_name == "Novak"
    assert criteria.prize_low is None
    assert criteria.prize_high == pytest.approx(2000.0)