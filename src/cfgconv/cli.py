"""Интерфейс командной строки."""

import argparse
import sys
from typing import List, Optional

from .converter import convert_file
from .errors import ConfigError

EXIT_OK = 0
EXIT_ERROR = 1
PROGRAM_NAME = "cfgconv"


def build_arg_parser() -> argparse.ArgumentParser:
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog=PROGRAM_NAME,
        description=(
            "Преобразует учебный конфигурационный язык в YAML "
            "(результат выводится в стандартный вывод)."
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        metavar="FILE",
        help="путь к входному файлу на учебном конфигурационном языке",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Запускает преобразование и возвращает код завершения."""
    args = build_arg_parser().parse_args(argv)
    try:
        output = convert_file(args.input)
    except (ConfigError, OSError, UnicodeDecodeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    sys.stdout.write(output)
    return EXIT_OK
