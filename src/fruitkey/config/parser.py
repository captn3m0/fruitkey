import ply.yacc as yacc

from .lexer import tokens  # noqa: F401 — ply needs this in scope
from .model import Config, ConfigSyntaxError, Mapping, Rule

# Module-level state set before each parse call.
_aliases: dict[str, str] = {}
_rules: list[Rule] = []
_filename: str = ""


def _resolve_selector(sel: str, lineno: int) -> str:
    """Resolve a selector to a bundle ID."""
    if sel == "*":
        return "NSGlobalDomain"
    if sel.startswith("@"):
        name = sel[1:]
        if name not in _aliases:
            raise ConfigSyntaxError(
                f"undefined alias '@{name}'", filename=_filename, lineno=lineno
            )
        return _aliases[name]
    # Bare identifier, treat as bundle ID.
    return sel


# --- Grammar rules ---


def p_config(p):
    """config : stmts"""
    pass


def p_stmts_many(p):
    """stmts : stmts stmt"""
    pass


def p_stmts_empty(p):
    """stmts : empty"""
    pass


def p_empty(p):
    """empty :"""
    pass


def p_stmt(p):
    """stmt : alias
            | block
            | oneliner
            | NEWLINE"""
    pass


def p_alias(p):
    """alias : AT IDENT EQUALS STRING newlines"""
    _aliases[p[2]] = p[4]


def p_block(p):
    """block : selectors LBRACE newlines mappings RBRACE"""
    selectors = p[1]
    mappings = p[4]
    _rules.append(Rule(selectors=selectors, mappings=mappings))


def p_oneliner(p):
    """oneliner : selector SLASH label EQUALS shortcut newlines"""
    sel = p[1]
    label = p[3]
    shortcut = p[5]
    resolved = _resolve_selector(sel, p.lineno(1))
    _rules.append(
        Rule(
            selectors=[resolved],
            mappings=[Mapping(label=label, shortcut=shortcut, lineno=p.lineno(3))],
        )
    )


def p_selectors_one(p):
    """selectors : selector"""
    p[0] = [_resolve_selector(p[1], p.lineno(1))]


def p_selectors_many(p):
    """selectors : selectors COMMA selector"""
    p[0] = p[1] + [_resolve_selector(p[3], p.lineno(3))]


def p_selector_star(p):
    """selector : STAR"""
    p[0] = "*"


def p_selector_alias(p):
    """selector : AT IDENT"""
    p[0] = f"@{p[2]}"


def p_selector_ident(p):
    """selector : IDENT"""
    p[0] = p[1]


def p_mappings_many(p):
    """mappings : mappings mapping"""
    p[0] = p[1] + [p[2]]


def p_mappings_empty(p):
    """mappings : empty"""
    p[0] = []


def p_mapping(p):
    """mapping : label EQUALS shortcut newlines"""
    p[0] = Mapping(label=p[1], shortcut=p[3], lineno=p.lineno(1))


def p_label_string(p):
    """label : STRING"""
    p[0] = p[1]


def p_label_ident(p):
    """label : IDENT"""
    p[0] = p[1]


def p_shortcut_string(p):
    """shortcut : STRING"""
    p[0] = p[1]


def p_shortcut_ident(p):
    """shortcut : IDENT"""
    p[0] = p[1]


def p_newlines(p):
    """newlines : NEWLINE
               | newlines NEWLINE
               | empty"""
    pass


def p_error(p):
    if p:
        raise ConfigSyntaxError(
            f"unexpected token '{p.value}'", filename=_filename, lineno=p.lineno
        )
    raise ConfigSyntaxError("unexpected end of file", filename=_filename)


_parser = yacc.yacc(debug=False, write_tables=False)


def parse_string(
    text: str,
    filename: str = "",
    aliases: dict[str, str] | None = None,
) -> tuple[Config, dict[str, str]]:
    """Parse a config string.

    Returns (Config, aliases_dict). The aliases dict includes any aliases
    defined in this file merged with the ones passed in.
    """
    global _aliases, _rules, _filename

    _aliases = dict(aliases) if aliases else {}
    _rules = []
    _filename = filename

    from .lexer import build_lexer

    lexer = build_lexer()
    # Ensure input ends with newline so the grammar works.
    if text and not text.endswith("\n"):
        text += "\n"
    _parser.parse(text, lexer=lexer)

    config = Config(rules=list(_rules))
    return config, dict(_aliases)
