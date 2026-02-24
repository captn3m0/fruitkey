# Hacking on fruitkey

## Project structure

```
src/fruitkey/
  cli.py              click entry point
  generate.py         generate command
  config/
    __init__.py        config loader (reads directory, merges files)
    model.py           data model (Config, Rule, Mapping)
    lexer.py           ply lexer
    parser.py          ply LALR(1) parser
  ax/
    permissions.py     AXIsProcessTrusted() check
    app.py             NSWorkspace app resolution (bundle ID -> PID)
    menu.py            recursive AXUIElement menu bar walker
    convert.py         AX modifier bitmask -> NSUserKeyEquivalents
  sync/
    defaults.py        defaults read/write subprocess wrappers
    diff.py            desired vs current diff computation
    apply.py           write changes, register apps, reload prefs
tests/
  test_lexer.py
  test_parser.py
  test_convert.py
  test_diff.py
```

## Setup

```
uv sync
uv run pytest
```

## Config grammar

The config format is parsed with [ply](https://www.dabeaz.com/ply/) (Python
Lex-Yacc). The lexer and parser live in `config/lexer.py` and
`config/parser.py`.

### Tokens

| Token    | Pattern                            |
|----------|------------------------------------|
| AT       | `@`                                |
| STAR     | `*`                                |
| LBRACE   | `{`                                |
| RBRACE   | `}`                                |
| EQUALS   | `=`                                |
| COMMA    | `,`                                |
| SLASH    | `/`                                |
| STRING   | `"[^"]*"` (quotes stripped)        |
| IDENT    | `[a-zA-Z_…][a-zA-Z0-9_.\-…]*`     |
| NEWLINE  | `\n+`                              |
| COMMENT  | `#[^\n]*` (discarded)              |

Whitespace (space, tab) is ignored. Newlines are significant -- they terminate
statements and mappings.

### Grammar (EBNF-ish)

```
config      = stmts
stmts       = { stmt }
stmt        = alias | block | oneliner | NEWLINE

alias       = AT IDENT EQUALS STRING newlines
block       = selectors LBRACE newlines mappings RBRACE
oneliner    = selector SLASH label EQUALS shortcut newlines

selectors   = selector { COMMA selector }
selector    = STAR | AT IDENT | IDENT

mappings    = { mapping }
mapping     = label EQUALS shortcut newlines

label       = STRING | IDENT
shortcut    = STRING | IDENT
newlines    = NEWLINE { NEWLINE } | empty
```

### Lexer ambiguity: `@`

`@` serves double duty: alias/selector prefix (`@slack`) and the Cmd modifier
in shortcuts (`@s`). This is resolved by requiring shortcut values to be
quoted strings (`"@s"`). The lexer always emits `AT` as a standalone token;
it never appears inside an `IDENT`.

### Alias resolution

Aliases are resolved during parsing, not as a separate pass. The parser
maintains a `_aliases` dict populated by alias statements. When a selector
`@name` is encountered, it is immediately looked up. An undefined alias is
a parse error with a line number.

Aliases from `fruitkey.conf` are passed to subsequent file parses via the
`aliases` parameter to `parse_string()`.

### Parser state

ply's yacc requires grammar actions to communicate via module-level state.
Before each `parse_string()` call, the module globals `_aliases`, `_rules`,
and `_filename` are reset. This means the parser is not reentrant, which is
fine for a CLI tool.

The `write_tables=False` flag is set on the yacc instance to avoid writing
`parsetab.py` cache files. The grammar is small enough that table generation
is instant.

## Accessibility API layer

The `ax/` package wraps macOS Accessibility APIs via pyobjc. The key entry
point is `ax/menu.py:walk_menu_bar(pid)`.

### How menu walking works

1. `AXUIElementCreateApplication(pid)` creates an AX reference to the app
2. `kAXMenuBarAttribute` gets the menu bar element
3. `kAXChildrenAttribute` recurses through menu items
4. Each item's attributes are read: `kAXTitleAttribute`,
   `kAXMenuItemCmdCharAttribute`, `kAXMenuItemCmdModifiersAttribute`,
   `kAXRoleAttribute`
5. `AXMenu` role elements are transparent containers -- we recurse through
   them without counting them as depth levels

This mirrors the approach in the `menucli` Rust reference implementation.

### Modifier bitmask

The AX API uses a non-standard bitmask for `kAXMenuItemCmdModifiers`:

| Bit | Value | Meaning                   |
|-----|-------|---------------------------|
| 0   | 0x1   | Shift                     |
| 1   | 0x2   | Option                    |
| 2   | 0x4   | Control                   |
| 3   | 0x8   | No Command (Cmd excluded) |

If bit 3 is not set, Command is implied. This is converted to
`NSUserKeyEquivalents` format by `ax/convert.py:ax_mods_to_nsuserkey()`.

### Unicode escapes in strings

Quoted strings support `\uXXXX` and `\UXXXX` escape sequences, which are
expanded to the corresponding Unicode character during lexing. This is how
non-ASCII key characters (arrows, function keys, etc.) are represented:

```
Back = "~\u2190"       # Option + Left Arrow
Forward = "~\u2192"    # Option + Right Arrow
```

The `generate` command outputs shortcuts with `\uXXXX` escapes so the
codepoints are visible and editable. The AX API returns private-use-area
codepoints (U+F700-F703) for arrow keys; `ax_mods_to_nsuserkey()` converts
these to the standard Unicode arrows (U+2190-U+2193) that
`NSUserKeyEquivalents` expects.

## Sync pipeline

1. `config/__init__.py:load_config()` reads and merges all `.conf` files
2. `Config.by_domain()` collapses rules into `{domain: {label: shortcut}}`
3. For each domain, `sync/defaults.py:read_key_equivalents()` reads the
   current state via `defaults export <domain> -` piped through `plistlib`
4. `sync/diff.py:compute_diff()` compares desired vs current
5. On `--apply`, `sync/apply.py` does a read-modify-write merge (preserving
   shortcuts set by other tools), writes via `defaults write`, registers
   domains in `com.apple.custommenu.apps`, and kills `cfprefsd`

## Tests

```
uv run pytest tests/ -v
```

Tests cover the lexer, parser, modifier conversion, and diff logic. The AX
and defaults layers require a running macOS system and are tested manually:

```
fruitkey generate com.apple.TextEdit
fruitkey sync
fruitkey sync --apply
```
