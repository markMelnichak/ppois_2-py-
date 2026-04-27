from __future__ import annotations

from datetime import datetime
from xml.sax import ContentHandler, SAXException, make_parser

from exceptions.app_exceptions import ValidationError, XmlReadError
from models.tournament_record import TournamentRecord
from services.validator import Validator


class TournamentHandler(ContentHandler):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[TournamentRecord] = []
        self.current_tag = ""
        self.current_data: dict[str, str] = {}
        self.buffer: list[str] = []

    def startElement(self, name: str, attrs) -> None:
        self.current_tag = name
        self.buffer = []

        if name == "tournament":
            self.current_data = {}

    def characters(self, content: str) -> None:
        self.buffer.append(content)

    def endElement(self, name: str) -> None:
        text = "".join(self.buffer).strip()

        if name in {
            "tournament_name",
            "held_on",
            "sport_name",
            "winner_full_name",
            "winner_fullname",
            "prize_amount",
        }:
            self.current_data[name] = text

        if name == "tournament":
            item = self._build_record()
            self.items.append(item)

        self.current_tag = ""
        self.buffer = []

    def _build_record(self) -> TournamentRecord:
        try:
            tournament_name = self.current_data["tournament_name"]
            held_on = datetime.fromisoformat(self.current_data["held_on"])
            sport_name = self.current_data["sport_name"]
            winner_full_name = self.current_data.get("winner_full_name")
            if winner_full_name is None:
                winner_full_name = self.current_data["winner_fullname"]
            prize_amount = float(self.current_data["prize_amount"])

            Validator.validate_record(
                tournament_name=tournament_name,
                held_on=held_on,
                sport_name=sport_name,
                winner_full_name=winner_full_name,
                prize_amount=prize_amount,
            )

            return TournamentRecord(
                tournament_name=tournament_name,
                held_on=held_on,
                sport_name=sport_name,
                winner_fullname=winner_full_name,
                prize_amount=prize_amount,
            )
        #ошибка может возникать сама внутри опасной операции, тогда питон авоматически создает
        #исключеннию и передает его в except
        except KeyError as error:
            raise XmlReadError(
                f"В XML отсутствует обязательный тег: {error}"
            ) from error
        except ValueError as error:
            raise XmlReadError(
                f"Некорректный формат данных в XML: {error}"
            ) from error
        except ValidationError:
            raise


class XmlSaxReader:
    def load(self, path: str) -> list[TournamentRecord]:
        Validator.validate_file_path(path)

        try:
            parser = make_parser()
            handler = TournamentHandler()
            parser.setContentHandler(handler)#назначить объект handler обработчиком событий SAX-парсера.

            with open(path, "r", encoding="utf-8") as file:#with--авто закрытие файла
                # после завершения блока
                parser.parse(file)#handler.startElement(...) handler.characters(...) handler.endElement(...)
                # вызываются автоматически

            return handler.items

        except OSError as error:
            raise XmlReadError(f"Не удалось открыть XML-файл: {error}" ) from error
        except SAXException as error:#     from error говорит Python:
            # новая ошибка XmlReadError возникла из-за старой ошибки OSError.
            raise XmlReadError( f"Ошибка SAX-разбора XML: {error}" ) from error
        except Exception as error:#если Python уже зашёл в один except,
            # остальные except этого же try уже не проверяются.

            if isinstance(error, (XmlReadError, ValidationError)):
                raise
            raise XmlReadError(f"Ошибка чтения XML-файла: {error}") from error