import click


@click.group(invoke_without_command=True)
@click.pass_context
def main(ctx):
    """Per-application keyboard shortcut manager for macOS."""
    if ctx.invoked_subcommand is None:
        ctx.invoke(sync)


@main.command()
@click.argument("bundle_id")
def generate(bundle_id):
    """Generate a config file for a running app.

    BUNDLE_ID is the app's bundle identifier (e.g. com.apple.TextEdit).
    The app must be running.
    """
    from .generate import generate_config

    path = generate_config(bundle_id)
    click.echo(f"wrote {path}")


@main.command()
@click.option(
    "--apply", is_flag=True, default=False, help="Apply changes (default is dry-run)."
)
def sync(apply):
    """Sync shortcuts from config to macOS defaults.

    Default is dry-run: shows what would change. Pass --apply to write.
    """
    from .config import load_config
    from .sync.apply import sync as do_sync

    config = load_config()
    desired = config.by_domain()
    if not desired:
        click.echo("no mappings found in config.")
        return

    do_sync(desired, apply=apply)
