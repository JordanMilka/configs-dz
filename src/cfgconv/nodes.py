"""Узлы синтаксического дерева учебного конфигурационного языка."""

from dataclasses import dataclass
from typing import Tuple, Union


@dataclass(frozen=True)
class Number:
    """Целочисленный литерал."""

    value: int


@dataclass(frozen=True)
class String:
    """Строковый литерал без кавычек."""

    value: str


@dataclass(frozen=True)
class Ref:
    """Вычисление константы: #{имя}."""

    name: str
    line: int
    column: int


@dataclass(frozen=True)
class Declaration:
    """Объявление вида имя := значение;."""

    name: str
    value: "Value"
    line: int
    column: int


@dataclass(frozen=True)
class Mapping:
    """Словарь begin ... end."""

    entries: Tuple[Declaration, ...]


@dataclass(frozen=True)
class Program:
    """Весь входной текст: набор объявлений верхнего уровня."""

    declarations: Tuple[Declaration, ...]


Value = Union[Number, String, Ref, Mapping]
