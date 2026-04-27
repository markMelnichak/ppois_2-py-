
from __future__ import annotations
from datetime import datetime, time

from PySide6.QtWidgets import QDialog, QDialogButtonBox

from exceptions.app_exceptions import ValidationError, XmlReadError, XmlWriteError
from models.delete_criteria import DeleteCriteria
from models.paginator import Paginator
from models.search_criteria import SearchCriteria
from models.tournament_record import TournamentRecord
from models.repository import TournamentRepository
from services.validator import Validator
from services.xml_dom_writer import XmlDomWriter
from services.xml_sax_reader import XmlSaxReader
from views.delete_dialog import DeleteDialog
from views.main_window import MainWindow
from views.record_dialog import RecordDialog
from views.search_dialog import SearchDialog


class AppController:
    def __init__(self, window: MainWindow) -> None:
        self.window = window# window — это не тип и не класс,
        # а имя переменной, в которую передали конкретный объект MainWindow.

        self.repository = TournamentRepository()
        self.paginator: Paginator[TournamentRecord] = Paginator()#Paginator(Generic[T])

        self.xml_reader = XmlSaxReader()
        self.xml_writer = XmlDomWriter()

        self.search_dialog: SearchDialog | None = None
        #отложеннное создание обьекта(при вызове "Найти")
        self.search_paginator: Paginator[TournamentRecord] = Paginator()

        self._connect_main_window()
        self.refresh_table()

    def _connect_main_window(self) -> None:
        self.window.add_action.triggered.connect(self.add_record)
        self.window.search_action.triggered.connect(self.open_search_dialog)
        self.window.delete_action.triggered.connect(self.delete_records)
        self.window.open_action.triggered.connect(self.open_file)
        self.window.save_action.triggered.connect(self.save_file)
        self.window.clear_action.triggered.connect(self.clear_records)
        self.window.exit_action.triggered.connect(self.window.close)

        self.window.pagination.first_clicked.connect(self.go_first_page)
        self.window.pagination.prev_clicked.connect(self.go_prev_page)
        self.window.pagination.next_clicked.connect(self.go_next_page)
        self.window.pagination.last_clicked.connect(self.go_last_page)
        self.window.pagination.page_size_changed.connect(self.change_page_size)

    def refresh_table(self) -> None:
        records = self.paginator.get_page_items()

        self.window.show_records(records)#  основная перерисовка таблицы.
        self.window.update_pagination_info(
            current_page=self.paginator.current_page,
            total_pages=self.paginator.total_pages,
            total_items=self.paginator.total_items,
        )

    def add_record(self) -> None:
        dialog = RecordDialog(self.window)

        if dialog.exec() != QDialog.DialogCode.Accepted:#открыть диалоговое окно и если
            # пользователь закрыл его не через Accepted,выйти из метода
            return

        tournament_name, held_on, sport_name, winner_name, prize_amount = dialog.get_data()

        try:
            Validator.validate_record(
                tournament_name=tournament_name,
                held_on=held_on,
                sport_name=sport_name,
                winner_full_name=winner_name,
                prize_amount=prize_amount,
            )

            held_on_dt = datetime.combine(held_on, time.min)#|+время тк TournamentRecord, held_on типа datetime,а не date.
            # валидатор проверил эти локальные значения,
            # а потом из этих же значений создаётся настоящий объект TournamentRecord.
            record = TournamentRecord(
                tournament_name=tournament_name,
                held_on=held_on_dt,
                sport_name=sport_name,
                winner_fullname=winner_name,
                prize_amount=prize_amount,
            )

            self.repository.add(record)
            self.paginator.set_items(self.repository.get_all())
            self.paginator.last()
            self.refresh_table()

            self.window.show_info("Добавление", "Запись успешно добавлена.")

        except ValidationError as error:
            self.window.show_warning("Ошибка валидации", str(error))

    # Если при валидации возникнет ValidationError,
    # выполнение блока try остановится, объект TournamentRecord не будет создан,
    # а управление перейдёт в except.

    def open_file(self) -> None:
        path = self.window.get_open_file_path()

        if not path:
            return

        try:
            records = self.xml_reader.load(path)
            self.repository.replace_all(records)#полностью замена новыми
            self.paginator.set_items(self.repository.get_all())
            self.refresh_table()

            self.window.show_info(
                "Открытие XML",
                f"Загружено записей: {self.repository.count()}",
            )

        except (XmlReadError, ValidationError) as error:
            self.window.show_warning("Ошибка открытия XML", str(error))

    def save_file(self) -> None:
        path = self.window.get_save_file_path()

        if not path:
            return

        if not path.lower().endswith(".xml"):
            path += ".xml"

        try:
            self.xml_writer.save(path, self.repository.get_all())
            self.window.show_info("Сохранение XML", "Файл успешно сохранён.")

        except XmlWriteError as error:
            self.window.show_warning("Ошибка сохранения XML", str(error))

    def clear_records(self) -> None:
        if self.repository.count() == 0:
            self.window.show_info("Очистка", "Список записей уже пуст.")
            return

        confirmed = self.window.confirm(
            "Подтверждение очистки",
            "Вы действительно хотите удалить все записи из текущей таблицы?",
        )

        if not confirmed:
            return

        self.repository.clear()
        self.paginator.set_items([])
        self.refresh_table()

        self.window.show_info("Очистка", "Все записи удалены.")

    def open_search_dialog(self) -> None:
        self.search_dialog = SearchDialog(
            sport_names=self.repository.get_sport_names(),#только заполнение
            # выподающего списка
            parent=self.window,
        )
        self.search_paginator = Paginator()

        find_button = self.search_dialog.buttons.button(
            QDialogButtonBox.StandardButton.Ok
        )#достать из блока кнопок кнопку Ok, то есть нашу кнопку “Найти”,
        # и сохранить ссылку на неё в переменную find_button.
        find_button.clicked.connect(self.run_search)

        self.search_dialog.pagination.first_clicked.connect(self.search_first_page)
        #Этот метод должен перевести search_paginator
        # на первую страницу и обновить таблицу результатов поиска.
        self.search_dialog.pagination.prev_clicked.connect(self.search_prev_page)
        self.search_dialog.pagination.next_clicked.connect(self.search_next_page)
        self.search_dialog.pagination.last_clicked.connect(self.search_last_page)
        self.search_dialog.pagination.page_size_changed.connect(
            self.change_search_page_size
        )

        self.search_dialog.update_pagination_info(
            current_page=self.search_paginator.current_page,
            total_pages=self.search_paginator.total_pages,
            total_items=self.search_paginator.total_items,
        )

        self.search_dialog.exec()#открывает диалоговое окно поиска и держит его активным,
        # пока пользователь его не закроет.
        self.search_dialog = None#прекрашение активности окна после закрытия

    def run_search(self) -> None:
        if self.search_dialog is None:
            return

        try:
            criteria = self.search_dialog.get_criteria()
            records = self.repository.find(criteria)
            #Передаём критерии в репозиторий.
            # Репозиторий ищет записи, которые подходят под условия.
            self.search_paginator.set_items(records)
            self.refresh_search_table()

            if not records:
                self.window.show_info(
                    "Поиск",
                    "По заданным критериям записи не найдены.",
                )

        except ValidationError as error:
            self.window.show_warning("Ошибка поиска", str(error))
#прекращает выполняться только тот уровень на котором отловлена ошибка
    #Если в run_search() будет ошибка: то окно поиска остаётся открытым
    def refresh_search_table(self) -> None:
        if self.search_dialog is None:
            return

        records = self.search_paginator.get_page_items()

        self.search_dialog.show_records(records)
        self.search_dialog.update_pagination_info(
            current_page=self.search_paginator.current_page,
            total_pages=self.search_paginator.total_pages,
            total_items=self.search_paginator.total_items,
        )

    def delete_records(self) -> None:
        dialog = DeleteDialog(
            sport_names=self.repository.get_sport_names(),
            parent=self.window,
        )

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        criteria = dialog.get_criteria()
        search_criteria = self._delete_to_search_criteria(criteria)#потому что поиск только
        # по search для этого delete_to_search_criteria( преобразует del->search

        records_to_delete = self.repository.find(search_criteria)
        count = len(records_to_delete)

        if count == 0:
            self.window.show_info(
                "Удаление",
                "По заданным критериям записи для удаления не найдены.",
            )
            return

        confirmed = self.window.confirm(
            "Подтверждение удаления",
            f"Будет удалено записей: {count}. Продолжить?",
        )

        if not confirmed:
            return

        removed_count = self.repository.delete(criteria)

        self.paginator.set_items(self.repository.get_all())
        self.refresh_table()

        self.window.show_info(
            "Удаление",
            f"Удалено записей: {removed_count}.",
        )

    @staticmethod
    def _delete_to_search_criteria(criteria: DeleteCriteria) -> SearchCriteria:
        return SearchCriteria(
            name_or_date=criteria.name_or_date,
            sport_name=criteria.sport_name,
            winner_name=criteria.winner_name,
            prize_low=criteria.prize_low,
            prize_high=criteria.prize_high,
            earnings_low=criteria.earnings_low,
            earnings_high=criteria.earnings_high,
        )

    def go_first_page(self) -> None:
        self.paginator.first()
        self.refresh_table()

    def go_prev_page(self) -> None:
        self.paginator.prev()
        self.refresh_table()

    def go_next_page(self) -> None:
        self.paginator.next()
        self.refresh_table()

    def go_last_page(self) -> None:
        self.paginator.last()
        self.refresh_table()

    def change_page_size(self, page_size: int) -> None:
        self.paginator.set_page_size(page_size)
        self.refresh_table()

    def search_first_page(self) -> None:
        self.search_paginator.first()
        self.refresh_search_table()

    def search_prev_page(self) -> None:
        self.search_paginator.prev()
        self.refresh_search_table()

    def search_next_page(self) -> None:
        self.search_paginator.next()
        self.refresh_search_table()

    def search_last_page(self) -> None:
        self.search_paginator.last()
        self.refresh_search_table()

    def change_search_page_size(self, page_size: int) -> None:
        self.search_paginator.set_page_size(page_size)
        self.refresh_search_table()