import click

from .defaults import (
    read_custommenu_apps,
    read_key_equivalents,
    reload_preferences,
    write_custommenu_apps,
    write_key_equivalents,
)
from .diff import compute_diff, format_diff


def sync(desired_by_domain: dict[str, dict[str, str]], apply: bool) -> None:
    """Sync shortcut configuration to macOS defaults.

    If apply is False (dry-run), just prints the diff.
    If apply is True, writes changes and reloads preferences.
    """
    any_changes = False

    for domain in sorted(desired_by_domain):
        desired = desired_by_domain[domain]
        current = read_key_equivalents(domain)
        entries = compute_diff(desired, current)

        output = format_diff(domain, entries)
        click.echo(output)

        if entries:
            any_changes = True

        if apply and entries:
            # Read-modify-write: merge into existing, don't clobber unmanaged shortcuts.
            merged = dict(current)
            for e in entries:
                match e.kind:
                    case "add" | "change":
                        merged[e.label] = e.new_shortcut
                    case "remove":
                        merged.pop(e.label, None)

            write_key_equivalents(domain, merged)

    if apply and any_changes:
        # Register all domains with the custom menu apps list.
        existing_apps = set(read_custommenu_apps())
        all_domains = set(desired_by_domain.keys()) - {"NSGlobalDomain"}
        new_apps = all_domains - existing_apps
        if new_apps:
            updated = list(existing_apps | new_apps)
            write_custommenu_apps(updated)

        reload_preferences()
        click.echo("\napplied.")
    elif apply and not any_changes:
        click.echo("\nnothing to apply.")
    elif not apply and any_changes:
        click.echo("\ndry-run. use --apply to write changes.")
