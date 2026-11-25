"""Тесты интерфейса командной строки."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from cfgconv.cli import EXIT_ERROR, EXIT_OK, main

ARGPARSE_ERROR = 2
SRC_DIR = Path(__file__).resolve().parent.parent / "src"


def write_source(tmp_path, text):
    """Записывает текст во временный файл и возвращает путь."""
    path = tmp_path / "input.conf"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_converts_file_to_stdout(tmp_path, capsys):
    """Результат попадает в стандартный вывод."""
    path = write_source(tmp_path, "x := 1;")
    code = main(["--input", path])
    assert code == EXIT_OK
    assert capsys.readouterr().out == "x: 1\n"


def test_short_key(tmp_path, capsys):
    """Короткий ключ -i работает так же, как --input."""
    path = write_source(tmp_path, "x := 2;")
    assert main(["-i", path]) == EXIT_OK
    assert capsys.readouterr().out == "x: 2\n"


def test_bom_is_tolerated(tmp_path, capsys):
    """BOM в начале файла не мешает разбору."""
    path = tmp_path / "bom.conf"
    path.write_bytes("\ufeffx := 1;".encode("utf-8"))
    assert main(["-i", str(path)]) == EXIT_OK
    assert capsys.readouterr().out == "x: 1\n"


def test_syntax_error_goes_to_stderr(tmp_path, capsys):
    """Синтаксическая ошибка выводится в stderr, stdout пуст."""
    path = write_source(tmp_path, "x := ;")
    assert main(["-i", path]) == EXIT_ERROR
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Ошибка" in captured.err
    assert "строка 1" in captured.err


def test_name_error_goes_to_stderr(tmp_path, capsys):
    """Необъявленная константа сообщается как ошибка."""
    path = write_source(tmp_path, "x := #{y};")
    assert main(["-i", path]) == EXIT_ERROR
    assert "не объявлена" in capsys.readouterr().err


def test_missing_file(tmp_path, capsys):
    """Отсутствующий файл сообщается как ошибка."""
    assert main(["-i", str(tmp_path / "none.conf")]) == EXIT_ERROR
    assert "Ошибка" in capsys.readouterr().err


def test_invalid_encoding(tmp_path, capsys):
    """Файл не в UTF-8 сообщается как ошибка."""
    path = tmp_path / "bad.conf"
    path.write_bytes(b"\xff\xfe\x00")
    assert main(["-i", str(path)]) == EXIT_ERROR
    assert "Ошибка" in capsys.readouterr().err


def test_missing_argument():
    """Без ключа --input argparse завершает работу с ошибкой."""
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == ARGPARSE_ERROR


def test_module_entry_point(tmp_path):
    """Запуск python -m cfgconv работает как отдельный процесс."""
    path = write_source(tmp_path, 'a := @"Привет";')
    env = dict(
        os.environ, PYTHONPATH=str(SRC_DIR), PYTHONIOENCODING="utf-8"
    )
    result = subprocess.run(
        [sys.executable, "-m", "cfgconv", "-i", path],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )
    assert result.returncode == EXIT_OK
    assert result.stdout == "a: Привет\n"
