

class AppError(Exception):
    """Базовое исключение приложения."""


class RepositoryError(AppError):
    """Ошибка, связанная с работой репозитория."""


class InvalidRecordError(RepositoryError):
    """Ошибка некорректной записи турнира."""


class InvalidCriteriaError(RepositoryError):
    """Ошибка некорректных критериев поиска или удаления."""


class ValidationError(AppError):
    """Ошибка валидации пользовательских данных."""


class XmlError(AppError):
    """Базовая ошибка работы с XML."""


class XmlReadError(XmlError):
    """Ошибка чтения XML-файла."""


class XmlWriteError(XmlError):
    """Ошибка записи XML-файла."""