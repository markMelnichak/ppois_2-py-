from __future__ import annotations
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QToolBar,
    QVBoxLayout,
    QWidget,
)
from models.tournament_record import TournamentRecord
from views.pagination_widget import PaginationWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Турниры")
        self.resize(1100,650)
        self._create_actions()
        self._create_menu()
        self._create_toolbar()
        self._create_central_widget()

    def _create_actions(self)->None:
        self.add_action=QAction("Добавить", self)
        self.delete_action=QAction("Удалить", self)
        self.search_action=QAction("Поиск", self)
        self.open_action = QAction("Открыть XML", self)
        self.save_action = QAction("Сохранить XML", self)
        self.clear_action = QAction("Очистить", self)
        self.exit_action = QAction("Выход", self)

    def _create_menu(self)->None:
        file_menu = self.menuBar().addMenu("Файл")
        file_menu.addAction(self.open_action)
        file_menu.addAction(self.save_action)
        file_menu.addSeparator()
        file_menu.addAction(self.exit_action)
        records_menu = self.menuBar().addMenu("Записи")
        records_menu.addAction(self.add_action)
        records_menu.addAction(self.search_action)
        records_menu.addAction(self.search_action)
        records_menu.addAction(self.delete_action)
        records_menu.addSeparator()
        records_menu.addAction(self.clear_action)

    def _create_toolbar(self) -> None:
        toolbar = QToolBar("Панель инструментов")
        self.addToolBar(toolbar)
        toolbar.addAction(self.add_action)
        toolbar.addAction(self.search_action)
        toolbar.addAction(self.delete_action)
        toolbar.addSeparator()
        toolbar.addAction(self.open_action)
        toolbar.addAction(self.save_action)
        toolbar.addSeparator()
        toolbar.addAction(self.clear_action)

    def _create_central_widget(self) -> None:
        container = QWidget()
        layout = QVBoxLayout(container)
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            [
                "Название турнира",
                "Дата проведения",
                "Вид спорта",
                "ФИО победителя",
                "Размер призовых",
                "Заработок победителя",
            ]
        )
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)#запрет редактирования
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.pagination = PaginationWidget()
        layout.addWidget(self.table)
        layout.addWidget(self.pagination)

        self.setCentralWidget(container)

    def show_records(self, records: list[TournamentRecord]) -> None:
        self.table.setRowCount(len(records))
        for row, record in enumerate(records):#enumerate позволяет получать номер эл.+сам элемент
            values = [
                record.tournament_name,
                record.held_on.strftime("%d.%m.%Y"),
                record.sport_name,
                record.winner_fullname,
                f"{record.prize_amount:.2f}",
                f"{record.winner_earnings:.2f}",#округление до 2 зн.
            ]

            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(value))

        self.table.resizeColumnsToContents()

    def update_pagination_info(
            self,
            current_page: int,
            total_pages: int,
            total_items: int,
    ) -> None:
        self.pagination.update_info(
            current_page=current_page,
            total_pages=total_pages,
            total_items=total_items,
        )

    def get_open_file_path(self) -> str:
        path, _ = QFileDialog.getOpenFileName(# _ фильтр не используетс
            self,
            "Открыть XML-файл",
            "",
            "XML files (*.xml);;All files (*.*)",
        )
        return path

    def get_save_file_path(self) -> str:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить XML-файл",
            "",
            "XML files (*.xml);;All files (*.*)",
        )
        return path

    def show_info(self, title: str, message: str) -> None:
        QMessageBox.information(self, title, message)

    def show_warning(self, title: str, message: str) -> None:
        QMessageBox.warning(self, title, message)

    def confirm(self, title: str, message: str) -> bool:
        result = QMessageBox.question(
            self,
            title,
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,# по умолчанию
        )

        return result == QMessageBox.StandardButton.Yes# сравнивает переданный результат с Yes
        # ->true/false