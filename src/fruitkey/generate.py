from pathlib import Path

from .ax.app import find_running_app
from .ax.menu import MenuItem, walk_menu_bar
from .ax.permissions import ensure_trusted
from .config import CONFIG_DIR


def generate_config(bundle_id: str) -> Path:
    """Generate a commented-out config file for a running app.

    Returns the path to the generated file.
    Raises SystemExit if the file already exists, or the app isn't running,
    or accessibility permissions are missing.
    """
    ensure_trusted()

    config_dir = CONFIG_DIR
    config_dir.mkdir(parents=True, exist_ok=True)

    out_path = config_dir / f"{bundle_id}.conf"
    if out_path.exists():
        raise SystemExit(f"config already exists: {out_path}")

    pid = find_running_app(bundle_id)
    items = walk_menu_bar(pid)

    text = _format_config(bundle_id, items)
    out_path.write_text(text)
    return out_path


def _format_config(bundle_id: str, items: list[MenuItem]) -> str:
    lines: list[str] = []
    lines.append(f"# fruitkey generated config for {bundle_id}")
    lines.append("# Uncomment lines to remap shortcuts.")
    lines.append("# Shortcut format: @ = Cmd, $ = Shift, ~ = Option, ^ = Control")
    lines.append("")
    lines.append(f"{bundle_id} {{")

    # Group items by top-level menu.
    current_group = None
    for item in items:
        if not item.shortcut:
            continue
        # Extract top-level menu name from path.
        group = item.path.split(" > ")[0] if " > " in item.path else ""
        if group and group != current_group:
            if current_group is not None:
                lines.append("")
            lines.append(f"    # --- {group} ---")
            current_group = group

        label = item.title
        # Quote the label if it contains spaces or special characters.
        if " " in label or any(c in label for c in "{}=/#"):
            label = f'"{label}"'
        shortcut = f'"{_escape_unicode(item.shortcut)}"'
        lines.append(f"    # {label} = {shortcut}")

    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def _escape_unicode(s: str) -> str:
    """Escape non-ASCII characters as \\uXXXX sequences."""
    return "".join(f"\\u{ord(c):04x}" if ord(c) > 127 else c for c in s)
