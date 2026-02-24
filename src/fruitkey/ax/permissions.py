import ApplicationServices


def ensure_trusted():
    """Check that this process has accessibility permissions.

    Raises SystemExit with a helpful message if not trusted.
    """
    trusted = ApplicationServices.AXIsProcessTrusted()
    if not trusted:
        raise SystemExit(
            "accessibility permission required\n"
            "enable it for your terminal in:\n"
            "  System Settings > Privacy & Security > Accessibility"
        )
