import plistlib
import subprocess

# defaults/killall can wedge against a stuck cfprefsd; never block forever.
_TIMEOUT = 10


def read_key_equivalents(domain: str) -> dict[str, str]:
    """Read NSUserKeyEquivalents for a domain via defaults export + plistlib."""
    try:
        result = subprocess.run(
            ["defaults", "export", domain, "-"],
            capture_output=True,
            check=True,
            timeout=_TIMEOUT,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return {}

    try:
        plist = plistlib.loads(result.stdout)
    except Exception:
        return {}

    return plist.get("NSUserKeyEquivalents", {})


def write_key_equivalents(domain: str, mappings: dict[str, str]) -> str | None:
    """Write NSUserKeyEquivalents for a domain.

    Returns None on success, or a reason string if the write failed. Sandboxed
    apps keep their prefs in ~/Library/Containers, where defaults blocks on a
    TCC decision that never arrives for a CLI; one such domain must not abort
    the whole sync.
    """
    if not mappings:
        try:
            subprocess.run(
                ["defaults", "delete", domain, "NSUserKeyEquivalents"],
                stderr=subprocess.DEVNULL,
                timeout=_TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            return "timed out (sandboxed app or TCC-protected domain)"
        return None

    # Build old-style plist dict string.
    pairs = " ".join(f'"{k}" = "{v}";' for k, v in mappings.items())
    plist_str = "{" + pairs + "}"
    try:
        subprocess.run(
            ["defaults", "write", domain, "NSUserKeyEquivalents", plist_str],
            capture_output=True,
            check=True,
            timeout=_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return "timed out (sandboxed app or TCC-protected domain)"
    except subprocess.CalledProcessError as e:
        detail = e.stderr.decode(errors="replace").strip() if e.stderr else ""
        return detail or f"defaults write failed (exit {e.returncode})"
    return None


def read_custommenu_apps() -> list[str]:
    """Read the list of apps registered for custom menu shortcuts."""
    try:
        result = subprocess.run(
            ["defaults", "export", "com.apple.universalaccess", "-"],
            capture_output=True,
            check=True,
            timeout=_TIMEOUT,
        )
        plist = plistlib.loads(result.stdout)
        apps = plist.get("com.apple.custommenu.apps", [])
        return list(apps)
    except Exception:
        return []


def register_custommenu_apps(bundle_ids: list[str]) -> list[str]:
    """Register bundle IDs in com.apple.custommenu.apps via -array-add.

    com.apple.universalaccess is TCC-protected, so these writes commonly fail
    even when the per-domain NSUserKeyEquivalents writes succeed. Returns the
    bundle IDs that could not be registered rather than raising, so a denial
    does not abort the rest of the sync.

    Each bundle ID must appear exactly once in the array for the shortcuts to
    show up in System Settings, so already-registered IDs are skipped.
    """
    existing = set(read_custommenu_apps())
    failed: list[str] = []

    for bundle_id in bundle_ids:
        if bundle_id in existing:
            continue
        try:
            subprocess.run(
                [
                    "defaults",
                    "write",
                    "com.apple.universalaccess",
                    "com.apple.custommenu.apps",
                    "-array-add",
                    bundle_id,
                ],
                capture_output=True,
                check=True,
                timeout=_TIMEOUT,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            failed.append(bundle_id)

    return failed


def reload_preferences() -> None:
    """Kill cfprefsd to force macOS to reload preferences."""
    try:
        subprocess.run(
            ["killall", "cfprefsd"],
            stderr=subprocess.DEVNULL,
            timeout=_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        pass
