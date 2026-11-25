"""Точка входа для запуска командой python -m cfgconv."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
