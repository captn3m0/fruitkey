import Cocoa


def find_running_app(bundle_id: str) -> int:
    """Find a running app by bundle ID and return its PID.

    Raises SystemExit if the app is not running.
    """
    workspace = Cocoa.NSWorkspace.sharedWorkspace()
    apps = workspace.runningApplications()
    for app in apps:
        bid = app.bundleIdentifier()
        if bid and bid == bundle_id:
            return app.processIdentifier()
    raise SystemExit(f"app not running: {bundle_id}")
