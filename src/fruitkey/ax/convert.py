def ax_mods_to_nsuserkey(cmd_char: str, mods: int) -> str:
    """Convert AX API cmd_char + modifier bitmask to NSUserKeyEquivalents string.

    AX modifier bitmask (from kAXMenuItemCmdModifiers):
      0x0 = Cmd only (Cmd is implied unless bit 3 set)
      0x1 = Shift
      0x2 = Option
      0x4 = Control
      0x8 = No Command

    NSUserKeyEquivalents modifier characters:
      @ = Cmd, $ = Shift, ~ = Option, ^ = Control
    """
    cmd_char = _AX_TO_UNICODE.get(cmd_char, cmd_char)
    parts: list[str] = []
    if not (mods & 0x8):
        parts.append("@")
    if mods & 0x4:
        parts.append("^")
    if mods & 0x2:
        parts.append("~")
    if mods & 0x1:
        parts.append("$")
    return "".join(parts) + cmd_char


# The AX API returns non-standard codepoints for arrow keys.
# NSUserKeyEquivalents uses standard Unicode arrows (U+2190-U+2193).
# Some apps use PUA (U+F700-F703), others return C1 control chars.
_AX_TO_UNICODE: dict[str, str] = {
    "\uF700": "\u2191",  # PUA Up
    "\uF701": "\u2193",  # PUA Down
    "\uF702": "\u2190",  # PUA Left
    "\uF703": "\u2192",  # PUA Right
    "\u0090": "\u2190",  # C1 Left (observed in Slack)
}
