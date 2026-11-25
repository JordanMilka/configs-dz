"""Тесты синтаксического разбора."""

import pytest

from cfgconv.errors import ConfigSyntaxError
from cfgconv.nodes import Mapping, Number, Ref, String
from cfgconv.parser import parse

ERROR_LINE = 2
ERROR_COLUMN = 6


def plain(node):
    """Преобразует узел дерева в простые типы Python."""
    if isinstance(node, (Number, String)):
        return node.value
    if isinstance(node, Ref):
        return ("ref", node.name)
    if isinstance(node, Mapping):
        return {e.name: plain(e.value) for e in node.entries}
    return {d.name: plain(d.value) for d in node.declarations}


def only_value(text):
    """Возвращает значение первого объявления."""
    return parse(text).declarations[0].value


@pytest.mark.parametrize(
    "literal, expected",
    [("0", 0), ("7", 7), ("42", 42), ("+15", 15), ("-8", -8), ("-0", 0)],
)
def test_number_literals(literal, expected):
    """Целые числа со знаком и без знака разбираются."""
    assert only_value(f"x := {literal};") == Number(expected)


@pytest.mark.parametrize(
    "literal", ["007", "1.5", "0x10", "--1", "+", "1e5", "- 1"]
)
def test_invalid_numbers(literal):
    """Недопустимые числа вызывают синтаксическую ошибку."""
    with pytest.raises(ConfigSyntaxError):
        parse(f"x := {literal};")


@pytest.mark.parametrize(
    "literal, expected",
    [
        ('@"Привет"', "Привет"),
        ('@""', ""),
        ('@"a % b"', "a % b"),
        ('@"x := 1;"', "x := 1;"),
        ('@"begin end"', "begin end"),
    ],
)
def test_string_literals(literal, expected):
    """Строки разбираются, содержимое не интерпретируется."""
    assert only_value(f"x := {literal};") == String(expected)


def test_multiline_string():
    """Строка может содержать перевод строки."""
    assert only_value('x := @"a\nb";') == String("a\nb")


@pytest.mark.parametrize(
    "name",
    ["a", "Abc", "x1", "A1b2", "beginning", "ending", "begin1", "Begin"],
)
def test_valid_names(name):
    """Допустимые имена, в том числе похожие на ключевые слова."""
    assert plain(parse(f"{name} := 1;")) == {name: 1}


@pytest.mark.parametrize(
    "name", ["1a", "_a", "a_b", "begin", "end", "имя", "a-b"]
)
def test_invalid_names(name):
    """Недопустимые и зарезервированные имена отклоняются."""
    with pytest.raises(ConfigSyntaxError):
        parse(f"{name} := 1;")


def test_empty_text():
    """Пустой текст является пустой программой."""
    assert plain(parse("")) == {}


def test_comment_on_own_line():
    """Комментарий на отдельной строке игнорируется."""
    assert plain(parse("% hello\nx := 1;\n")) == {"x": 1}


def test_comment_after_statement():
    """Комментарий после объявления игнорируется."""
    assert plain(parse("x := 1; % tail\ny := 2;")) == {"x": 1, "y": 2}


def test_comment_without_trailing_newline():
    """Комментарий в конце файла без перевода строки."""
    assert plain(parse("x := 1; % tail")) == {"x": 1}


def test_comment_hides_code():
    """Код внутри комментария не выполняется."""
    assert plain(parse("% x := 1;\n")) == {}


def test_percent_inside_string_is_not_comment():
    """Символ процента внутри строки не начинает комментарий."""
    assert plain(parse('x := @"100%"; y := 2;')) == {"x": "100%", "y": 2}


def test_empty_mapping():
    """Пустой словарь допустим."""
    assert plain(parse("x := begin end;")) == {"x": {}}


def test_mapping_with_entries():
    """Словарь с несколькими записями."""
    source = 'x := begin a := 1; b := @"s"; end;'
    assert plain(parse(source)) == {"x": {"a": 1, "b": "s"}}


def test_nested_mappings():
    """Словари вкладываются на произвольную глубину."""
    source = "a := begin b := begin c := begin d := 1; end; end; end;"
    assert plain(parse(source)) == {"a": {"b": {"c": {"d": 1}}}}


def test_mapping_with_all_value_kinds():
    """В словаре допустимы все виды значений."""
    source = 'm := begin n := 1; s := @"t"; r := #{k}; d := begin end; end;'
    expected = {"m": {"n": 1, "s": "t", "r": ("ref", "k"), "d": {}}}
    assert plain(parse(source)) == expected


def test_comments_inside_mapping():
    """Комментарии допустимы внутри словаря."""
    source = "m := begin\n% note\nn := 1; % tail\nend;\n"
    assert plain(parse(source)) == {"m": {"n": 1}}


def test_reference_node():
    """Обращение к константе разбирается с пробелами внутри скобок."""
    assert plain(parse("x := #{ abc };")) == {"x": ("ref", "abc")}


def test_cyrillic_in_comments_and_strings():
    """Кириллица в строках и комментариях поддерживается."""
    source = '% Комментарий\nx := @"Строка";'
    assert plain(parse(source)) == {"x": "Строка"}


BAD_SOURCES = [
    "x := 1",
    "x = 1;",
    "x := ;",
    ":= 1;",
    "x := 1;;",
    "x := begin",
    "x := begin y := 1;",
    "x := begin y := 1; end",
    "x := end;",
    'x := @"abc;',
    'x := @abc";',
    "x := 'abc';",
    "x := #{};",
    "x := #{a;",
    "x := #(a);",
    "x := # {a};",
    "x := [1];",
    "x := 1 2;",
    "1 := 2;",
    "x := begin y 1; end;",
    "x := begin 1; end;",
    "x := 1; y",
    "x := {abc};",
    "x := 1\ny := 2;",
]


@pytest.mark.parametrize("source", BAD_SOURCES)
def test_syntax_errors(source):
    """Некорректные тексты вызывают ConfigSyntaxError."""
    with pytest.raises(ConfigSyntaxError):
        parse(source)


def test_error_position_is_reported():
    """Ошибка содержит строку и столбец."""
    with pytest.raises(ConfigSyntaxError) as info:
        parse("x := 1;\ny := ;")
    error = info.value
    assert (error.line, error.column) == (ERROR_LINE, ERROR_COLUMN)
    assert str(error).startswith("строка 2, столбец 6")


def test_unexpected_character_message():
    """Недопустимый символ называется в сообщении."""
    with pytest.raises(ConfigSyntaxError) as info:
        parse("x := 1;\ny := $;")
    assert "недопустимый символ" in info.value.message
    assert (info.value.line, info.value.column) == (ERROR_LINE, ERROR_COLUMN)


def test_unexpected_end_message():
    """Преждевременный конец текста сообщается отдельно."""
    with pytest.raises(ConfigSyntaxError) as info:
        parse("x := 1")
    assert "конец" in info.value.message
