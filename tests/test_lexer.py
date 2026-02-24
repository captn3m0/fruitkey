import pytest

from fruitkey.config.lexer import build_lexer
from fruitkey.config.model import ConfigSyntaxError


def tokenize(text):
    lexer = build_lexer()
    lexer.input(text)
    tokens = []
    while True:
        tok = lexer.token()
        if not tok:
            break
        tokens.append((tok.type, tok.value))
    return tokens


def test_alias_line():
    toks = tokenize('@slack = "com.tinyspeck.slackmac"\n')
    types = [t[0] for t in toks]
    assert types == ["AT", "IDENT", "EQUALS", "STRING", "NEWLINE"]
    assert toks[1][1] == "slack"
    assert toks[3][1] == "com.tinyspeck.slackmac"


def test_block():
    toks = tokenize("""
    * {
        Copy = Paste
        "New ..."  = NOTHING
    }
    """)
    types = [t[0] for t in toks]
    assert types == [
        "NEWLINE",
        "STAR",
        "LBRACE",
        "NEWLINE",
        "IDENT",
        "EQUALS",
        "IDENT",
        "NEWLINE",
        "STRING",
        "EQUALS",
        "IDENT",
        "NEWLINE",
        "RBRACE",
        "NEWLINE",
    ]


def test_comment_stripped():
    toks = tokenize("# this is a comment\n")
    types = [t[0] for t in toks]
    assert types == ["NEWLINE"]


def test_ident_with_dots():
    toks = tokenize("com.apple.TextEdit\n")
    assert toks[0] == ("IDENT", "com.apple.TextEdit")


def test_comma():
    toks = tokenize("@a, @b\n")
    types = [t[0] for t in toks]
    assert types == ["AT", "IDENT", "COMMA", "AT", "IDENT", "NEWLINE"]


def test_slash():
    toks = tokenize('@app/"Label"\n')
    types = [t[0] for t in toks]
    assert "SLASH" in types


def test_ident_with_ellipsis():
    toks = tokenize("New\u2026\n")
    assert toks[0] == ("IDENT", "New\u2026")


def test_string_unicode_escape_lowercase():
    toks = tokenize(r'"~\u2190"' + "\n")
    assert toks[0] == ("STRING", "~\u2190")


def test_string_unicode_escape_uppercase():
    toks = tokenize(r'"~\U2190"' + "\n")
    assert toks[0] == ("STRING", "~\u2190")


def test_string_no_escape():
    toks = tokenize('"@s"\n')
    assert toks[0] == ("STRING", "@s")


def test_illegal_char():
    with pytest.raises(ConfigSyntaxError, match="unexpected character"):
        tokenize("!\n")
