from __future__ import annotations
from datetime import date
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)


class RecordDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.setWindowTitle("Добавление записи")
        self.resize(450, 260)
        self.tournament_name_edit = QLineEdit()
        self.held_on_edit = QDateEdit()
        self.held_on_edit.setCalendarPopup(True)
        # включает вспомогательный календарь
        self.held_on_edit.setDate(QDate.currentDate())

        self.sport_name_edit = QLineEdit()
        self.winner_full_name_edit = QLineEdit()

        self.prize_amount_edit = QDoubleSpinBox()
        self.prize_amount_edit.setRange(0.01, 1_000_000_000.0)
        self.prize_amount_edit.setDecimals(2)#знаки после запятой
        self.prize_amount_edit.setSingleStep(100.0)

        form = QFormLayout()#попарно группирует название поля и виджета для ввода
        form.addRow("Название турнира:", self.tournament_name_edit)
        form.addRow("Дата проведения:", self.held_on_edit)
        form.addRow("Вид спорта:", self.sport_name_edit)
        form.addRow("ФИО победителя:", self.winner_full_name_edit)
        form.addRow("Размер призовых:", self.prize_amount_edit)

        self.buttons = QDialogButtonBox()#контейнер для стандартных кнопок диалога
        self.buttons.addButton(QDialogButtonBox.StandardButton.Ok)
        self.buttons.addButton(QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Добавить")
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")

        self.buttons.accepted.connect(self.accept)#сигнал срабатывает при положительной кнопке
        self.buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.buttons)

    def get_data(self) -> tuple[str, date, str, str, float]:
        q_date = self.held_on_edit.date()
        held_on = date(q_date.year(), q_date.month(), q_date.day())
        return (
            self.tournament_name_edit.text(),
            held_on,
            self.sport_name_edit.text(),
            self.winner_full_name_edit.text(),
            self.prize_amount_edit.value(),
        )