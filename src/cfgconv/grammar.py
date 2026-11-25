"""Грамматика учебного конфигурационного языка для библиотеки Lark."""

GRAMMAR = r"""
start: statement*

statement: NAME ":=" value ";"

?value: NUMBER -> number
      | STRING -> string
      | REF -> ref
      | mapping

mapping: "begin" statement* "end"

NAME: /[a-zA-Z][a-zA-Z0-9]*/
NUMBER: /[+-]?([1-9][0-9]*|0)/
STRING: /@"[^"]*"/
REF: /#\{\s*[a-zA-Z][a-zA-Z0-9]*\s*\}/
COMMENT: /%[^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT
"""
