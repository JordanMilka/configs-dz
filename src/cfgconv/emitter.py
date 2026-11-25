"""Вывод результата в формате YAML."""

from typing import Any, Dict

import yaml

YAML_WIDTH = 1_000_000


def to_yaml(data: Dict[str, Any]) -> str:
    """Сериализует словарь в YAML с сохранением порядка ключей."""
    return yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=YAML_WIDTH,
    )
