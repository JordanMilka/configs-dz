"""Тесты вычисления констант."""

import pytest

from cfgconv.errors import ConfigNameError
from cfgconv.evaluator import evaluate
from cfgconv.parser import parse

ERROR_LINE = 2
ERROR_COLUMN = 6


def run(text):
    """Разбирает и вычисляет текст."""
    return evaluate(parse(text))


def test_plain_values():
    """Литералы вычисляются в значения Python."""
    assert run('a := 1; b := @"s";') == {"a": 1, "b": "s"}


def test_reference_to_number():
    """Ссылка на число даёт это число."""
    assert run("a := 5; b := #{a};") == {"a": 5, "b": 5}


def test_reference_to_string():
    """Ссылка на строку даёт эту строку."""
    assert run('a := @"hi"; b := #{a};') == {"a": "hi", "b": "hi"}


def test_reference_chain():
    """Ссылки могут образовывать цепочку."""
    source = "a := 1; b := #{a}; c := #{b};"
    assert run(source) == {"a": 1, "b": 1, "c": 1}


def test_reference_to_mapping_gives_independent_copy():
    """Ссылка на словарь даёт независимую копию."""
    result = run("a := begin x := 1; end; b := #{a};")
    assert result == {"a": {"x": 1}, "b": {"x": 1}}
    assert result["a"] is not result["b"]


def test_reference_inside_mapping():
    """Внутри словаря доступны константы верхнего уровня."""
    result = run("k := 9; m := begin v := #{k}; end;")
    assert result == {"k": 9, "m": {"v": 9}}


def test_reference_inside_nested_mapping():
    """Ссылка работает на любой глубине вложенности."""
    source = "k := 3; a := begin b := begin c := #{k}; end; end;"
    assert run(source) == {"k": 3, "a": {"b": {"c": 3}}}


def test_reference_with_spaces():
    """Пробелы внутри #{ } допустимы."""
    assert run("a := 1; b := #{ a };") == {"a": 1, "b": 1}


def test_undefined_reference():
    """Необъявленная константа вызывает ошибку с позицией."""
    with pytest.raises(ConfigNameError) as info:
        run("x := 1;\ny := #{z};")
    assert (info.value.line, info.value.column) == (ERROR_LINE, ERROR_COLUMN)
    assert "'z'" in info.value.message


def test_forward_reference():
    """Использование константы до объявления запрещено."""
    with pytest.raises(ConfigNameError):
        run("a := #{b}; b := 1;")


def test_self_reference():
    """Константа не может ссылаться на саму себя."""
    with pytest.raises(ConfigNameError):
        run("a := #{a};")


def test_duplicate_top_level_name():
    """Повторное объявление на верхнем уровне запрещено."""
    with pytest.raises(ConfigNameError) as info:
        run("a := 1;\na := 2;")
    assert info.value.line == ERROR_LINE


def test_duplicate_name_in_mapping():
    """Повтор ключа внутри словаря запрещён."""
    with pytest.raises(ConfigNameError):
        run("m := begin a := 1; a := 2; end;")


def test_same_key_in_different_mappings():
    """Одинаковые ключи в разных словарях допустимы."""
    source = "a := begin x := 1; end; b := begin x := 2; end;"
    assert run(source) == {"a": {"x": 1}, "b": {"x": 2}}


def test_nested_names_are_not_constants():
    """Ключи вложенных словарей не являются константами."""
    with pytest.raises(ConfigNameError):
        run("a := begin x := 1; end; b := #{x};")


def test_nested_key_may_shadow_constant():
    """Ключ словаря может совпадать с именем константы."""
    source = "x := 1; a := begin x := 2; y := #{x}; end;"
    assert run(source) == {"x": 1, "a": {"x": 2, "y": 1}}


def test_order_is_preserved():
    """Порядок объявлений сохраняется."""
    assert list(run("b := 1; a := 2; c := 3;")) == ["b", "a", "c"]


def test_empty_program():
    """Пустая программа даёт пустой словарь."""
    assert run("") == {}
