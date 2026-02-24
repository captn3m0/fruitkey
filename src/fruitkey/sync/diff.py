from dataclasses import dataclass


@dataclass
class DiffEntry:
    label: str
    kind: str  # "add", "change", "remove"
    new_shortcut: str | None = None
    old_shortcut: str | None = None


def compute_diff(
    desired: dict[str, str], current: dict[str, str]
) -> list[DiffEntry]:
    """Compute the diff between desired and current shortcut mappings.

    Returns a list of DiffEntry describing adds, changes, and removals.
    """
    entries: list[DiffEntry] = []

    for label, shortcut in sorted(desired.items()):
        if label not in current:
            entries.append(DiffEntry(label=label, kind="add", new_shortcut=shortcut))
        elif current[label] != shortcut:
            entries.append(
                DiffEntry(
                    label=label,
                    kind="change",
                    new_shortcut=shortcut,
                    old_shortcut=current[label],
                )
            )

    return entries


def format_diff(domain: str, entries: list[DiffEntry]) -> str:
    """Format diff entries for display."""
    if not entries:
        return f"{domain}: (no changes)"

    lines = [f"{domain}:"]
    for e in entries:
        match e.kind:
            case "add":
                lines.append(f'  + "{e.label}" = "{e.new_shortcut}"')
            case "change":
                lines.append(
                    f'  ~ "{e.label}" = "{e.old_shortcut}" -> "{e.new_shortcut}"'
                )
            case "remove":
                lines.append(f'  - "{e.label}" = "{e.old_shortcut}"')
    return "\n".join(lines)
