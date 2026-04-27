from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)


class PaginationWidget(QWidget):
    first_clicked = Signal()
    prev_clicked = Signal()
    next_clicked = Signal()
    last_clicked = Signal()
    page_size_changed = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.first_button = QPushButton("Первая")
        self.prev_button = QPushButton("Назад")
        self.next_button = QPushButton("Вперёд")
        self.last_button = QPushButton("Последняя")

        self.info_label = QLabel("Страница 1 из 1 | Записей: 0")

        self.page_size_box = QComboBox()
        self.page_size_box.addItems(["5", "10", "20", "50"])
        self.page_size_box.setCurrentText("10")

        layout = QHBoxLayout(self)
        layout.addWidget(self.first_button)
        layout.addWidget(self.prev_button)
        layout.addWidget(self.next_button)
        layout.addWidget(self.last_button)
        layout.addStretch()
        layout.addWidget(QLabel("Записей на странице:"))
        layout.addWidget(self.page_size_box)
        layout.addWidget(self.info_label)

        self.first_button.clicked.connect(self.first_clicked.emit)
        self.prev_button.clicked.connect(self.prev_clicked.emit)
        self.next_button.clicked.connect(self.next_clicked.emit)
        self.last_button.clicked.connect(self.last_clicked.emit)
        self.page_size_box.currentTextChanged.connect(self._emit_page_size)

    def _emit_page_size(self, text: str) -> None:
        self.page_size_changed.emit(int(text))

    def update_info(
        self,
        current_page: int,
        total_pages: int,
        total_items: int,
    ) -> None:
        self.info_label.setText(
            f"Страница {current_page} из {total_pages} | Записей: {total_items}"
        )

        has_items = total_items > 0
        self.first_button.setEnabled(has_items and current_page > 1)
        self.prev_button.setEnabled(has_items and current_page > 1)
        self.next_button.setEnabled(has_items and current_page < total_pages)
        self.last_button.setEnabled(has_items and current_page < total_pages)
