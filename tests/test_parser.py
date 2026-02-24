import pytest

from fruitkey.config.model import ConfigSyntaxError
from fruitkey.config.parser import parse_string


def test_alias_definition():
    config, aliases = parse_string('@slack = "com.tinyspeck.slackmac"\n')
    assert aliases["slack"] == "com.tinyspeck.slackmac"
    assert config.rules == []


def test_wildcard_block():
    text = '* {\n    Copy = "@c"\n}\n'
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert "NSGlobalDomain" in domains
    assert domains["NSGlobalDomain"]["Copy"] == "@c"


def test_alias_selector():
    text = '@app = "com.foo.Bar"\n@app {\n    Save = "@s"\n}\n'
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert "com.foo.Bar" in domains
    assert domains["com.foo.Bar"]["Save"] == "@s"


def test_comma_selectors():
    text = """
        @a = "com.a"
        @b = "com.b"
        @a, @b {
            Copy = "@c"
        }
        * {
            "Paste" = "@v"
            "Paste..." = "$v"
        }
    """
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert domains == {
        "com.a": {"Copy": "@c"},
        "com.b": {"Copy": "@c"},
        "NSGlobalDomain": {"Paste": "@v", "Paste...": "$v"},
    }


def test_bare_bundle_id_selector():
    text = 'com.apple.TextEdit {\n    Save = "@s"\n}\n'
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert "com.apple.TextEdit" in domains


def test_oneliner():
    text = '@app = "com.foo"\n@app/"Send" = "@$s"\n'
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert domains["com.foo"]["Send"] == "@$s"


def test_undefined_alias():
    with pytest.raises(ConfigSyntaxError, match="undefined alias"):
        parse_string("@bogus {\n    X = Y\n}\n")


def test_later_rules_override():
    text = 'com.foo {\n    Copy = "@c"\n}\ncom.foo {\n    Copy = "@x"\n}\n'
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert domains["com.foo"]["Copy"] == "@x"


def test_string_labels_and_shortcuts():
    text = '* {\n    "Save As..." = "@$s"\n}\n'
    config, _ = parse_string(text)
    domains = config.by_domain()
    assert domains["NSGlobalDomain"]["Save As..."] == "@$s"


def test_shared_aliases():
    """Aliases passed in from a previous parse are available."""
    config, _ = parse_string(
        '@app {\n    Y = "@y"\n}\n',
        aliases={"app": "com.foo"},
    )
    assert "com.foo" in config.by_domain()
    assert config.by_domain()["com.foo"]["Y"] == "@y"


def test_empty_input():
    config, aliases = parse_string("")
    assert config.rules == []
    assert aliases == {}
