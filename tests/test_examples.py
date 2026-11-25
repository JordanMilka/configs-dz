"""Тесты примеров конфигураций из каталога examples."""

from pathlib import Path

import pytest
import yaml

from cfgconv.converter import convert_text

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"

EXPECTED = {
    "game_server.conf": {
        "defaultPort": 25565,
        "maxPlayers": 20,
        "motd": "Добро пожаловать на сервер!",
        "server": {
            "name": "Survival",
            "port": 25565,
            "slots": 20,
            "greeting": "Добро пожаловать на сервер!",
            "limits": {"viewDistance": 12, "spawnProtection": 16},
        },
    },
    "ci_pipeline.conf": {
        "timeout": 600,
        "retries": 3,
        "image": "python-3.12",
        "build": {"image": "python-3.12", "timeout": 600, "retries": 3},
        "deploy": {
            "target": "production",
            "timeout": 120,
            "rollback": {"enabled": 1, "attempts": 3},
        },
    },
    "library.conf": {
        "currentYear": 2026,
        "loanDays": 14,
        "library": {
            "title": "Городская библиотека",
            "year": 2026,
            "rules": {
                "loanPeriod": 14,
                "maxBooks": 5,
                "balanceLimit": -100,
            },
            "featured": {
                "title": "Мастер и Маргарита",
                "author": "М. Булгаков",
                "copies": 3,
            },
        },
    },
}


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_example_converts(name):
    """Пример преобразуется в ожидаемую структуру YAML."""
    text = (EXAMPLES_DIR / name).read_text(encoding="utf-8")
    assert yaml.safe_load(convert_text(text)) == EXPECTED[name]


def test_every_example_is_covered():
    """Для каждого файла примера есть ожидаемый результат."""
    found = {path.name for path in EXAMPLES_DIR.glob("*.conf")}
    assert found == set(EXPECTED)
