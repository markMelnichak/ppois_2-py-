from __future__ import annotations
import sys
from PySide6.QtWidgets import QApplication
from controllers.app_controller import AppController
from views.main_window import MainWindow


def main() -> None:

    app = QApplication(sys.argv) # объект приложения PySide6.
    #sys.argv-список аргументов с которыми была запущена программа

    window = MainWindow()
    controller = AppController(window)

    window.controller = controller#Эта строка сохраняет контроллер внутри объекта окна.
    #чтобы контроллер не был удалён сборщиком мусора
    #к объекту window динамически добавить атрибут controller и положить туда ссылку на объект контроллера.

    window.show()
    sys.exit(app.exec())
    #app.exec() запустить GUI-приложение и ждать действий пользователя, пока окно не будет закрыто.
#второй этап sys.exit корреткно завершит программу как только app.exec() вернет 0

if __name__ == "__main__":
    main()