"""Вычисление констант и построение итогового словаря."""

import copy
from typing import Any, Dict, Tuple

from .errors import ConfigNameError
from .nodes import Declaration, Mapping, Number, Program, Ref, String

Constants = Dict[str, Any]


def evaluate(program: Program) -> Dict[str, Any]:
    """Вычисляет программу и возвращает значения верхнего уровня.

    Каждое объявление верхнего уровня становится константой, доступной
    последующим объявлениям через #{имя}.
    """
    constants: Constants = {}
    return build_mapping(program.declarations, constants, True)


def build_mapping(
    declarations: Tuple[Declaration, ...],
    constants: Constants,
    register: bool,
) -> Dict[str, Any]:
    """Строит словарь из объявлений.

    Если register истинно, значения также сохраняются как константы.
    """
    result: Dict[str, Any] = {}
    for declaration in declarations:
        if declaration.name in result:
            raise ConfigNameError(
                f"имя {declaration.name!r} уже объявлено",
                declaration.line,
                declaration.column,
            )
        value = evaluate_value(declaration.value, constants)
        result[declaration.name] = value
        if register:
            constants[declaration.name] = value
    return result


def evaluate_value(node: Any, constants: Constants) -> Any:
    """Вычисляет значение узла дерева."""
    if isinstance(node, (Number, String)):
        return node.value
    if isinstance(node, Ref):
        return resolve_reference(node, constants)
    if isinstance(node, Mapping):
        return build_mapping(node.entries, constants, False)
    raise TypeError(f"неизвестный узел дерева: {node!r}")


def resolve_reference(node: Ref, constants: Constants) -> Any:
    """Возвращает копию значения константы или выбрасывает ошибку."""
    if node.name not in constants:
        raise ConfigNameError(
            f"константа {node.name!r} не объявлена",
            node.line,
            node.column,
        )
    return copy.deepcopy(constants[node.name])
