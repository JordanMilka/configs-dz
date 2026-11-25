"""Тесты полного конвейера на вложенных конструкциях."""

from cfgconv.converter import convert_text

SOURCE = """\
% комментарий
base := 10;
title := @"Заголовок";
cfg := begin
    limit := #{base};
    inner := begin
        name := #{title};
        negative := -5;
    end;
end;
"""

EXPECTED = """\
base: 10
title: Заголовок
cfg:
  limit: 10
  inner:
    name: Заголовок
    negative: -5
"""


def test_full_pipeline():
    """Все конструкции языка вместе дают ожидаемый YAML."""
    assert convert_text(SOURCE) == EXPECTED


def test_empty_input():
    """Пустой вход даёт пустой словарь."""
    assert convert_text("") == "{}\n"
