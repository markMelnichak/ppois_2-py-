from __future__ import annotations

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from models.search_criteria import SearchCriteria
from models.tournament_record import TournamentRecord
from views.pagination_widget import PaginationWidget


class SearchDialog(QDialog):
    def __init__(
        self,
        sport_names: list[str],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self.setWindowTitle("Поиск записей")
        self.resize(1000, 650)

        self.name_or_date_edit = QLineEdit()
        self.name_or_date_edit.setPlaceholderText(
            "Например: Wimbledon или 2025-07-14"
        )
        #задает подсказку серым текстом
        self.name_or_date_edit.setMinimumWidth(320)

        self.sport_name_box = QComboBox()
        #выподающий список
        self.sport_name_box.addItem("")
        self.sport_name_box.addItems(sport_names)
        self.sport_name_box.setEditable(True)
        self.sport_name_box.setMinimumWidth(320)

        self.winner_name_edit = QLineEdit()
        self.winner_name_edit.setPlaceholderText("Можно ввести часть ФИО")
        self.winner_name_edit.setMinimumWidth(320)

        self.prize_low_edit = self._create_optional_number_box()
        self.prize_high_edit = self._create_optional_number_box()
        self.earnings_low_edit = self._create_optional_number_box()
        self.earnings_high_edit = self._create_optional_number_box()

        form = QFormLayout()
        form.addRow("Название турнира или дата:", self.name_or_date_edit)
        form.addRow("Вид спорта:", self.sport_name_box)
        form.addRow("ФИО победителя:", self.winner_name_edit)
        form.addRow(
            "Призовые от / до:",
            self._range_widget(self.prize_low_edit, self.prize_high_edit),
        )
        form.addRow(
            "Заработок от / до:",
            self._range_widget(self.earnings_low_edit, self.earnings_high_edit),
        )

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
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        #запретить пользователю редактировать ячейки таблицы напрямую.
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        #при клике выделять всю строку, а не одну ячейку.
        self.table.horizontalHeader().setStretchLastSection(True)
        #растянуть последний столбец до конца свободного места.

        self.pagination = PaginationWidget()

        self.buttons = QDialogButtonBox()
        #контейнер для кнопок диалога.
        self.buttons.addButton(QDialogButtonBox.StandardButton.Ok)
        self.buttons.addButton(QDialogButtonBox.StandardButton.Close)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Найти")
        self.buttons.button(QDialogButtonBox.StandardButton.Close).setText("Закрыть")

        self.buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(QLabel("Результаты поиска:"))
        layout.addWidget(self.table)
        layout.addWidget(self.pagination)
        layout.addWidget(self.buttons)

    @staticmethod
    def _create_optional_number_box() -> QDoubleSpinBox:
        box = QDoubleSpinBox()
        box.setMinimumWidth(150)
        box.setRange(-1.0, 1_000_000_000.0)
        box.setDecimals(2)
        box.setSingleStep(100.0)
        box.setSpecialValueText("Не задано")
        box.setValue(-1.0)#-1 тех маркер что ничего не было введено
        return box

    @staticmethod
    def _range_widget(low_box: QDoubleSpinBox, high_box: QDoubleSpinBox) -> QWidget:
        widget = QWidget()
        widget.setMinimumWidth(320)
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        layout.addWidget(low_box)
        layout.addWidget(QLabel("—"))
        layout.addWidget(high_box)

        return widget

    @staticmethod
    def _value_or_none(box: QDoubleSpinBox) -> float | None:
        value = box.value()

        if value < 0:
            return None

        return value

    def get_criteria(self) -> SearchCriteria:
        return SearchCriteria(
            name_or_date=self.name_or_date_edit.text(),
            sport_name=self.sport_name_box.currentText(),
            winner_name=self.winner_name_edit.text(),
            prize_low=self._value_or_none(self.prize_low_edit),
            prize_high=self._value_or_none(self.prize_high_edit),
            earnings_low=self._value_or_none(self.earnings_low_edit),
            earnings_high=self._value_or_none(self.earnings_high_edit),
        )

    def show_records(self, records: list[TournamentRecord]) -> None:
        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            values = [
                record.tournament_name,
                record.held_on.strftime("%d.%m.%Y"),
                record.sport_name,
                record.winner_fullname,
                f"{record.prize_amount:.2f}",
                f"{record.winner_earnings:.2f}",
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