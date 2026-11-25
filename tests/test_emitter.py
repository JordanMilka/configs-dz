"""Тесты вывода YAML."""

from cfgconv.emitter import to_yaml

REPEATS = 50


def test_flat_mapping():
    """Плоский словарь выводится построчно."""
    assert to_yaml({"a": 1, "b": -2}) == "a: 1\nb: -2\n"


def test_nested_mapping():
    """Вложенные словари выводятся с отступами."""
    assert to_yaml({"a": {"b": {"c": 1}}}) == "a:\n  b:\n    c: 1\n"


def test_empty_mapping():
    """Пустой словарь выводится как {}."""
    assert to_yaml({}) == "{}\n"


def test_unicode_is_not_escaped():
    """Кириллица выводится как есть."""
    assert to_yaml({"a": "Привет"}) == "a: Привет\n"


def test_key_order_is_preserved():
    """Порядок ключей не сортируется."""
    assert to_yaml({"b": 1, "a": 2}) == "b: 1\na: 2\n"


def test_numeric_string_is_quoted():
    """Строка, похожая на число, берётся в кавычки."""
    assert to_yaml({"a": "123"}) == "a: '123'\n"


def test_long_string_is_not_wrapped():
    """Длинные строки не переносятся."""
    text = " ".join(["слово"] * REPEATS)
    assert to_yaml({"a": text}) == "a: " + text + "\n"
