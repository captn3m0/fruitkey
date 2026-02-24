from fruitkey.sync.diff import compute_diff, format_diff


def test_add():
    desired = {"Copy": "@c"}
    current = {}
    entries = compute_diff(desired, current)
    assert len(entries) == 1
    assert entries[0].kind == "add"
    assert entries[0].label == "Copy"
    assert entries[0].new_shortcut == "@c"


def test_change():
    desired = {"Copy": "@x"}
    current = {"Copy": "@c"}
    entries = compute_diff(desired, current)
    assert len(entries) == 1
    assert entries[0].kind == "change"
    assert entries[0].old_shortcut == "@c"
    assert entries[0].new_shortcut == "@x"


def test_no_change():
    desired = {"Copy": "@c"}
    current = {"Copy": "@c"}
    entries = compute_diff(desired, current)
    assert len(entries) == 0


def test_format_diff_with_changes():
    desired = {"Copy": "@c", "Paste": "@x"}
    current = {"Paste": "@v"}
    entries = compute_diff(desired, current)
    output = format_diff("com.foo", entries)
    assert "com.foo:" in output
    assert "+" in output  # add
    assert "~" in output  # change


def test_arrow_shortcut_no_change():
    """Unicode arrow in both desired and current should match."""
    desired = {"Back": "~\u2190"}
    current = {"Back": "~\u2190"}
    entries = compute_diff(desired, current)
    assert len(entries) == 0


def test_arrow_shortcut_change():
    desired = {"Back": "~\u2190"}
    current = {"Back": "@\u2190"}
    entries = compute_diff(desired, current)
    assert len(entries) == 1
    assert entries[0].kind == "change"


def test_format_diff_no_changes():
    output = format_diff("com.foo", [])
    assert "no changes" in output
