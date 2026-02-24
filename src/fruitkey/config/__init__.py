from pathlib import Path

from .model import Config, ConfigSyntaxError
from .parser import parse_string

CONFIG_DIR = Path.home() / ".config" / "fruitkey"
ENTRY_POINT = "fruitkey.conf"


def load_config(config_dir: Path | None = None) -> Config:
    """Load and merge all .conf files from the config directory.

    Reads fruitkey.conf first (required), then all other .conf files
    in sorted order. Aliases from fruitkey.conf are shared across all files.
    """
    d = config_dir or CONFIG_DIR

    entry = d / ENTRY_POINT
    if not entry.exists():
        raise ConfigSyntaxError(f"config entry point not found: {entry}")

    # Parse entry point first to collect shared aliases.
    text = entry.read_text()
    merged_config, aliases = parse_string(text, filename=str(entry))

    # Parse remaining .conf files in sorted order.
    for path in sorted(d.glob("*.conf")):
        if path.name == ENTRY_POINT:
            continue
        text = path.read_text()
        config, file_aliases = parse_string(
            text, filename=str(path), aliases=aliases
        )
        # Merge aliases from this file into the shared set.
        aliases.update(file_aliases)
        merged_config.rules.extend(config.rules)

    return merged_config
