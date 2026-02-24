import plistlib
import subprocess


def read_key_equivalents(domain: str) -> dict[str, str]:
    """Read NSUserKeyEquivalents for a domain via defaults export + plistlib."""
    try:
        result = subprocess.run(
            ["defaults", "export", domain, "-"],
            capture_output=True,
            check=True,
        )
    except subprocess.CalledProcessError:
        return {}

    try:
        plist = plistlib.loads(result.stdout)
    except Exception:
        return {}

    return plist.get("NSUserKeyEquivalents", {})


def write_key_equivalents(domain: str, mappings: dict[str, str]) -> None:
    """Write NSUserKeyEquivalents for a domain."""
    if not mappings:
        subprocess.run(
            ["defaults", "delete", domain, "NSUserKeyEquivalents"],
            stderr=subprocess.DEVNULL,
        )
        return

    # Build old-style plist dict string.
    pairs = " ".join(f'"{k}" = "{v}";' for k, v in mappings.items())
    plist_str = "{" + pairs + "}"
    subprocess.run(
        ["defaults", "write", domain, "NSUserKeyEquivalents", plist_str],
        check=True,
    )


def read_custommenu_apps() -> list[str]:
    """Read the list of apps registered for custom menu shortcuts."""
    try:
        result = subprocess.run(
            ["defaults", "export", "com.apple.universalaccess", "-"],
            capture_output=True,
            check=True,
        )
        plist = plistlib.loads(result.stdout)
        apps = plist.get("com.apple.custommenu.apps", [])
        return list(apps)
    except Exception:
        return []


def write_custommenu_apps(apps: list[str]) -> None:
    """Write the list of apps registered for custom menu shortcuts."""
    apps_str = "(" + ", ".join(f'"{a}"' for a in apps) + ")"
    subprocess.run(
        [
            "defaults",
            "write",
            "com.apple.universalaccess",
            "com.apple.custommenu.apps",
            apps_str,
        ],
        check=True,
    )


def reload_preferences() -> None:
    """Kill cfprefsd to force macOS to reload preferences."""
    subprocess.run(["killall", "cfprefsd"], stderr=subprocess.DEVNULL)
