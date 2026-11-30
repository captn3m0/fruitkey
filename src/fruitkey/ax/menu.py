from dataclasses import dataclass

import ApplicationServices as AS
import CoreFoundation as CF

from .convert import ax_mods_to_nsuserkey


@dataclass
class MenuItem:
    title: str
    path: str
    shortcut: str | None
    depth: int


def walk_menu_bar(pid: int) -> list[MenuItem]:
    """Walk all menu items for the app with the given PID.

    Returns a flat list of MenuItems. Only items with shortcuts are included.
    """
    app_ref = AS.AXUIElementCreateApplication(pid)
    err, menubar = AS.AXUIElementCopyAttributeValue(
        app_ref, AS.kAXMenuBarAttribute, None
    )
    if err != 0 or menubar is None:
        raise SystemExit(
            f"cannot read menu bar for pid {pid} (AX error {err})\n"
            "is the app running and focused at least once?"
        )

    err, top_level = AS.AXUIElementCopyAttributeValue(
        menubar, AS.kAXChildrenAttribute, None
    )
    if err != 0 or not top_level:
        return []

    items: list[MenuItem] = []
    for child in top_level:
        _walk_element(child, "", 1, items)
    return items


def _walk_element(element, parent_path: str, depth: int, out: list[MenuItem]) -> None:
    """Recursively walk a menu element and collect items with shortcuts."""
    title = _get_str(element, AS.kAXTitleAttribute) or ""
    role = _get_str(element, AS.kAXRoleAttribute) or ""

    # Build path.
    if title:
        path = f"{parent_path} > {title}" if parent_path else title
    else:
        path = parent_path

    # Extract shortcut if present.
    cmd_char = _get_str(element, AS.kAXMenuItemCmdCharAttribute)
    if cmd_char and cmd_char.strip():
        cmd_mods = _get_int(element, AS.kAXMenuItemCmdModifiersAttribute)
        shortcut = ax_mods_to_nsuserkey(cmd_char, cmd_mods)
        out.append(MenuItem(title=title, path=path, shortcut=shortcut, depth=depth))

    # Recurse into children.
    err, children = AS.AXUIElementCopyAttributeValue(
        element, AS.kAXChildrenAttribute, None
    )
    if err != 0 or not children:
        return

    for child in children:
        child_role = _get_str(child, AS.kAXRoleAttribute) or ""
        if child_role == "AXMenu":
            # Transparent container -- recurse through without incrementing depth.
            err2, grandchildren = AS.AXUIElementCopyAttributeValue(
                child, AS.kAXChildrenAttribute, None
            )
            if err2 == 0 and grandchildren:
                for gc in grandchildren:
                    _walk_element(gc, path, depth + 1, out)
        else:
            _walk_element(child, path, depth + 1, out)


def _get_str(element, attr: str) -> str | None:
    err, value = AS.AXUIElementCopyAttributeValue(element, attr, None)
    if err != 0 or value is None:
        return None
    if isinstance(value, str):
        return value
    # CF string bridge.
    try:
        return str(value)
    except Exception:
        return None


def _get_int(element, attr: str) -> int:
    err, value = AS.AXUIElementCopyAttributeValue(element, attr, None)
    if err != 0 or value is None:
        return 0
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0
