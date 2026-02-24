# TODO

## Full ownership model

fruitkey should take 100% ownership of all keyboard shortcuts for managed
domains. The config file is the single source of truth — sync writes exactly
what the config says, nothing more.

### Generate: two-pass import

The `generate` command should build the config from two sources:

1. **AX menu walk** — current behavior. Walks the app's menu bar via
   Accessibility API to discover menu items and their shortcuts.
2. **Existing defaults** — read `NSUserKeyEquivalents` for the domain and
   include any shortcuts not already covered by the menu walk. Catches
   shortcuts that were set outside fruitkey or by previous fruitkey runs.

First passes produce the same commented-out config format. Pass 2 entries
should be uncommented, because they are always a no-op.

### Generate: diff on re-import

When the config file already exists, `generate` should:

- Re-run both passes and compare against the existing config.
- Print a diff showing new menu items or defaults entries not yet in the
  config file.
- Do not overwrite — just show what's new so the user can update manually.

This replaces the current `--force` need and makes `generate` safe to re-run.

### Sync: full replace

Sync should write the full set of shortcuts from the config, replacing
`NSUserKeyEquivalents` entirely instead of merging into existing values.

- Drop the read-modify-write merge in `apply.py`.
- Any shortcut not in the config gets removed.
- The diff should show removals (entries in current defaults but not in
  config).

### Sample App for E2E tests

We want a simple GUI app with a menu system and shortcuts that we can test with
