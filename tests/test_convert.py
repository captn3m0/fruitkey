from fruitkey.ax.convert import ax_mods_to_nsuserkey


def test_cmd_only():
    assert ax_mods_to_nsuserkey("S", 0) == "@S"


def test_shift_cmd():
    assert ax_mods_to_nsuserkey("S", 0x1) == "@$S"


def test_option_cmd():
    assert ax_mods_to_nsuserkey("W", 0x2) == "@~W"


def test_control_cmd():
    assert ax_mods_to_nsuserkey("F", 0x4) == "@^F"


def test_control_only_no_cmd():
    assert ax_mods_to_nsuserkey("F", 0x4 | 0x8) == "^F"


def test_all_modifiers():
    assert ax_mods_to_nsuserkey("X", 0x1 | 0x2 | 0x4) == "@^~$X"


def test_no_command_with_shift():
    assert ax_mods_to_nsuserkey("A", 0x1 | 0x8) == "$A"


def test_pua_left_arrow_converted():
    # AX API returns U+F702 for left arrow, should become U+2190
    assert ax_mods_to_nsuserkey("\uF702", 0x2 | 0x8) == "~\u2190"


def test_pua_right_arrow_converted():
    assert ax_mods_to_nsuserkey("\uF703", 0) == "@\u2192"


def test_pua_up_arrow_converted():
    assert ax_mods_to_nsuserkey("\uF700", 0) == "@\u2191"


def test_pua_down_arrow_converted():
    assert ax_mods_to_nsuserkey("\uF701", 0) == "@\u2193"


def test_c1_left_arrow_converted():
    # Some apps (Slack) return U+0090 for left arrow
    assert ax_mods_to_nsuserkey("\u0090", 0x2 | 0x8) == "~\u2190"


def test_non_pua_char_unchanged():
    assert ax_mods_to_nsuserkey("S", 0) == "@S"
