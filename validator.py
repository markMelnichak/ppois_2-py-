
from __future__ import annotations
from datetime import date
from exceptions.app_exceptions import ValidationError


class Validator:
    @staticmethod
    def validate_record(
        tournament_name: str,
        held_on: date,
        sport_name: str,
        winner_full_name: str,
        prize_amount: float,
    ) -> None:
        if not isinstance(tournament_name, str):
            raise ValidationError("Название турнира должно быть строкой.")
        if not tournament_name.strip():
            raise ValidationError("Название турнира не должно быть пустым.")

        if not isinstance(held_on, date):
            raise ValidationError("Дата проведения указана некорректно.")

        if not isinstance(sport_name, str):
            raise ValidationError("Вид спорта должен быть строкой.")
        if not sport_name.strip():
            raise ValidationError("Вид спорта не должен быть пустым.")

        if not isinstance(winner_full_name, str):
            raise ValidationError("ФИО победителя должно быть строкой.")
        if not winner_full_name.strip():
            raise ValidationError("ФИО победителя не должно быть пустым.")

        if not isinstance(prize_amount, (int, float)):
            raise ValidationError("Размер призовых должен быть числом.")
        if prize_amount <= 0:
            raise ValidationError("Размер призовых должен быть больше нуля.")

    @staticmethod
    def validate_range( low: float | None, high: float | None,field_name: str) -> None:
        if low is not None and not isinstance(low, (int, float)):
            raise ValidationError(
                f"Нижняя граница поля '{field_name}' должна быть числом."
            )

        if high is not None and not isinstance(high, (int, float)):
            raise ValidationError(
                f"Верхняя граница поля '{field_name}' должна быть числом."
            )

        if low is not None and high is not None and low > high:
            raise ValidationError(
                f"Для поля '{field_name}' нижняя граница не может быть больше верхней."
            )

    @staticmethod
    def validate_file_path(path: str) -> None:
        if not isinstance(path, str):
            raise ValidationError("Путь к файлу должен быть строкой.")
        if not path.strip():
            raise ValidationError("Путь к файлу не должен быть пустым.")