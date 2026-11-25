"""Полный конвейер преобразования: разбор, вычисление, вывод."""

from .emitter import to_yaml
from .evaluator import evaluate
from .parser import parse


def convert_text(text: str) -> str:
    """Преобразует текст на учебном языке в YAML."""
    return to_yaml(evaluate(parse(text)))


def convert_file(path: str) -> str:
    """Читает файл в UTF-8 и преобразует его содержимое в YAML."""
    with open(path, encoding="utf-8-sig") as handle:
        text = handle.read()
    return convert_text(text)
