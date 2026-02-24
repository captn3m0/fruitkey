import re

import ply.lex as lex

tokens = (
    "AT",
    "STAR",
    "LBRACE",
    "RBRACE",
    "EQUALS",
    "COMMA",
    "SLASH",
    "STRING",
    "IDENT",
    "NEWLINE",
)

t_AT = r"@"
t_STAR = r"\*"
t_LBRACE = r"\{"
t_RBRACE = r"\}"
t_EQUALS = r"="
t_COMMA = r","
t_SLASH = r"/"
t_ignore = " \t"


def t_COMMENT(t):
    r"\#[^\n]*"
    pass  # discard


def t_STRING(t):
    r'"[^"]*"'
    t.value = t.value[1:-1]
    t.value = _expand_unicode_escapes(t.value)
    return t


def _expand_unicode_escapes(s: str) -> str:
    r"""Expand \uXXXX and \UXXXX escape sequences to Unicode characters."""
    return re.sub(r"\\[uU]([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)


def t_IDENT(t):
    r"[a-zA-Z_\u2026][a-zA-Z0-9_.\-\u2026]*"
    return t


def t_NEWLINE(t):
    r"\n+"
    t.lexer.lineno += len(t.value)
    return t


def t_error(t):
    from .model import ConfigSyntaxError

    raise ConfigSyntaxError(
        f"unexpected character '{t.value[0]}'",
        lineno=t.lexer.lineno,
    )


def build_lexer():
    return lex.lex()
