# fruitkey

Per-application keyboard shortcut manager for macOS.

fruitkey lets you define shortcut remappings in config files and apply them
across multiple applications using the native `NSUserKeyEquivalents` system.
It can also introspect running apps to generate starter configs.

## Requirements

- macOS
- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- Accessibility permissions for your terminal (System Settings > Privacy &
  Security > Accessibility)

## Install

```
uv tool install .
```

Or run directly from the project:

```
uv run fruitkey
```

## Usage

### Generate a config for an app

The app must be running. fruitkey reads its menu bar via the Accessibility API
and writes a commented-out config file to `~/.config/fruitkey/`.

```
fruitkey generate com.apple.TextEdit
```

This creates `~/.config/fruitkey/com.apple.TextEdit.conf` with every menu
shortcut commented out. Uncomment the lines you want to remap and change the
shortcut values.

### Sync shortcuts

Running `fruitkey` with no arguments performs a dry-run sync. It reads your
config, compares it against what macOS currently has, and prints a diff:

```
fruitkey
```

Output looks like:

```
com.apple.TextEdit:
  + "Save As..." = "@$s"
  ~ "Copy" = "@c" -> "@$c"

dry-run. use --apply to write changes.
```

To actually write the changes:

```
fruitkey sync --apply
```

This writes via `defaults write`, registers the apps in the custom menu system,
and reloads `cfprefsd`.

## Config format

Config lives in `~/.config/fruitkey/`. The entry point is `fruitkey.conf`.
All `.conf` files in that directory are loaded.

### Aliases

Define short names for bundle IDs at the top of `fruitkey.conf`:

```
@slack = "com.tinyspeck.slackmac"
@chrome = "com.google.Chrome"
@textedit = "com.apple.TextEdit"
```

Aliases defined in `fruitkey.conf` are available in all other config files.

### Shortcut notation

Shortcuts use the raw `NSUserKeyEquivalents` format. Modifier characters:

| Character | Modifier |
|-----------|----------|
| `@`       | Command  |
| `$`       | Shift    |
| `~`       | Option   |
| `^`       | Control  |

The modifier characters are followed by the key. Examples:

- `"@s"` -- Cmd+S
- `"@$s"` -- Cmd+Shift+S
- `"@~n"` -- Cmd+Option+N
- `"^f"` -- Control+F

Shortcut values should be quoted.

### Block selectors

Remap shortcuts for one or more apps using a CSS-like block syntax:

```
# All apps (NSGlobalDomain)
* {
    Copy = "@c"
    Paste = "@v"
}

# Multiple apps
@slack, @chrome {
    "Find..." = "@f"
    "New Window" = "@n"
}

# Full bundle ID as selector
com.apple.TextEdit {
    "Save As..." = "@$s"
}
```

### One-liner syntax

For grouping the same shortcut across different apps with different menu
labels:

```
@slack/"Search" = "@f"
@chrome/"Find..." = "@f"
```

### Selectors

- `*` -- all apps (`NSGlobalDomain`)
- `@alias` -- resolved via alias table
- `com.bundle.Id` -- bare bundle ID, used as-is

### Labels

Labels are the menu item name as it appears in the app's menu bar. They are
passed directly to `defaults write` as `NSUserKeyEquivalents` keys. Both plain
menu item names (`"Save"`) and full menu paths work -- macOS handles both.

Quote labels that contain spaces or special characters.

### Comments

Single-line comments start with `#`:

```
# This is a comment
```

### Rule precedence

Later rules override earlier ones for the same (app, label) pair. Files are
loaded in alphabetical order after `fruitkey.conf`.

## License

GPL-3.0. See [LICENSE](LICENSE).
