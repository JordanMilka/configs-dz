"""Синтаксический разбор текста с помощью библиотеки Lark."""

from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedCharacters, UnexpectedInput

from .errors import ConfigSyntaxError
from .grammar import GRAMMAR
from .nodes import Declaration, Mapping, Number, Program, Ref, String

END_TOKEN_TYPE = "$END"
PARSER = Lark(GRAMMAR, parser="lalr", lexer="basic", start="start")


@v_args(inline=True)
class AstBuilder(Transformer):
    """Превращает дерево разбора Lark в неизменяемое дерево узлов."""

    def start(self, *statements):
        """Собирает программу из объявлений верхнего уровня."""
        return Program(tuple(statements))

    def statement(self, name, value):
        """Собирает объявление имя := значение;."""
        return Declaration(str(name), value, name.line, name.column)

    def number(self, token):
        """Собирает числовой литерал."""
        return Number(int(token))

    def string(self, token):
        """Собирает строку, отбрасывая обрамление @"..."."""
        return String(str(token)[2:-1])

    def ref(self, token):
        """Собирает обращение к константе #{имя}."""
        name = str(token)[2:-1].strip()
        return Ref(name, token.line, token.column)

    def mapping(self, *statements):
        """Собирает словарь begin ... end."""
        return Mapping(tuple(statements))


def describe_error(exc: UnexpectedInput) -> str:
    """Формирует понятное сообщение по исключению Lark."""
    if isinstance(exc, UnexpectedCharacters):
        return f"недопустимый символ {exc.char!r}"
    token = getattr(exc, "token", None)
    if token is None or token.type == END_TOKEN_TYPE:
        return "неожиданный конец текста"
    return f"неожиданная лексема {str(token)!r}"


def parse(text: str) -> Program:
    """Разбирает текст и возвращает дерево программы.

    При синтаксической ошибке выбрасывает ConfigSyntaxError.
    """
    try:
        tree = PARSER.parse(text)
    except UnexpectedInput as exc:
        raise ConfigSyntaxError(
            describe_error(exc),
            getattr(exc, "line", None),
            getattr(exc, "column", None),
        ) from exc
    return AstBuilder().transform(tree)
