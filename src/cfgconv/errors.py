"""Исключения инструмента преобразования конфигураций."""

from typing import Optional


class ConfigError(Exception):
    """Базовая ошибка обработки конфигурации."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        """Сохраняет текст ошибки и необязательную позицию в тексте."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self) -> str:
        """Возвращает сообщение с позицией, если она известна."""
        if self.line is None:
            return self.message
        return (
            f"строка {self.line}, столбец {self.column}: "
            f"{self.message}"
        )


class ConfigSyntaxError(ConfigError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigNameError(ConfigError):
    """Обращение к необъявленной константе или повтор имени."""
