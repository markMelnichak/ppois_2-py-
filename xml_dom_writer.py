from __future__ import annotations

from xml.dom.minidom import Document

from exceptions.app_exceptions import InvalidRecordError, XmlWriteError
from models.tournament_record import TournamentRecord
from services.validator import Validator


class XmlDomWriter:
    def save(self, path: str, items: list[TournamentRecord]) -> None:
        Validator.validate_file_path(path)

        try:
            doc = Document()

            root = doc.createElement("tournaments")
            doc.appendChild(root)

            for item in items:
                if not isinstance(item, TournamentRecord):
                    raise InvalidRecordError(
                        "Для записи в XML ожидаются только объекты TournamentRecord."
                    )

                node = doc.createElement("tournament")
                root.appendChild(node)

                self._add_text_node(doc, node, "tournament_name", item.tournament_name)
                self._add_text_node(doc, node, "held_on", item.held_on.isoformat())
                self._add_text_node(doc, node, "sport_name", item.sport_name)
                self._add_text_node(doc, node, "winner_full_name", item.winner_fullname)
                self._add_text_node(doc, node, "prize_amount", str(item.prize_amount))
                self._add_text_node(doc, node, "winner_earnings", str(item.winner_earnings))

            with open(path, "w", encoding="utf-8") as file:
                file.write(doc.toprettyxml(indent="  "))

        except OSError as error:
            raise XmlWriteError(
                f"Не удалось записать XML-файл: {error}"
            ) from error
        except Exception as error:
            if isinstance(error, (InvalidRecordError, XmlWriteError)):
                raise
            # повторно выкидываем исключение, которое было поймано except,
            # но уже как XmlWriteError с понятным сообщением для пользователя.
            raise XmlWriteError(
                f"Ошибка формирования XML-документа: {error}"
            ) from error

    @staticmethod
    def _add_text_node(
        doc: Document,
        parent,
        tag_name: str,
        value: str,
    ) -> None:
        node = doc.createElement(tag_name)
        text = doc.createTextNode(value)
        node.appendChild(text)
        parent.appendChild(node)