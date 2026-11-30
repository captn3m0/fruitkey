import click

from .defaults import (
    read_key_equivalents,
    register_custommenu_apps,
    reload_preferences,
    write_key_equivalents,
)
from .diff import compute_diff, format_diff


def sync(desired_by_domain: dict[str, dict[str, str]], apply: bool) -> None:
    """Sync shortcut configuration to macOS defaults.

    If apply is False (dry-run), just prints the diff.
    If apply is True, writes changes and reloads preferences.
    """
    any_changes = False
    write_errors: list[tuple[str, str]] = []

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

            error = write_key_equivalents(domain, merged)
            if error:
                write_errors.append((domain, error))
                click.echo(f"  ! write failed: {error}")

    if apply and any_changes:
        # Only register domains we actually wrote successfully.
        unwritten = {d for d, _ in write_errors}
        domains = sorted(set(desired_by_domain) - {"NSGlobalDomain"} - unwritten)
        failed = register_custommenu_apps(domains)

        reload_preferences()

        if write_errors:
            click.echo("\napplied, with errors.")
            click.echo("\nthese domains could not be written:")
            for domain, error in write_errors:
                click.echo(f"  {domain}: {error}")
        else:
            click.echo("\napplied.")

        if failed:
            # TCC protects com.apple.universalaccess. The shortcuts above are
            # written but will not show in System Settings until registered.
            click.echo(
                "\nwarning: could not register in com.apple.custommenu.apps "
                "(com.apple.universalaccess is TCC-protected):"
            )
            for bundle_id in failed:
                click.echo(f"  {bundle_id}")
            click.echo(
                "grant your terminal Full Disk Access, or add these manually in\n"
                "System Settings > Keyboard > Keyboard Shortcuts > App Shortcuts."
            )
    elif apply and not any_changes:
        click.echo("\nnothing to apply.")
    elif not apply and any_changes:
        click.echo("\ndry-run. use --apply to write changes.")
