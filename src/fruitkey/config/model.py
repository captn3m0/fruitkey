from dataclasses import dataclass, field


@dataclass
class Mapping:
    label: str
    shortcut: str
    lineno: int = 0


@dataclass
class Rule:
    """A block or one-liner mapping rule."""
    selectors: list[str]  # resolved bundle IDs or "NSGlobalDomain"
    mappings: list[Mapping] = field(default_factory=list)


@dataclass
class Config:
    rules: list[Rule] = field(default_factory=list)

    def by_domain(self) -> dict[str, dict[str, str]]:
        """Collapse all rules into {domain: {label: shortcut}}.

        Later rules override earlier ones for the same (domain, label) pair.
        """
        result: dict[str, dict[str, str]] = {}
        for rule in self.rules:
            for selector in rule.selectors:
                domain = selector
                if domain not in result:
                    result[domain] = {}
                for m in rule.mappings:
                    result[domain][m.label] = m.shortcut
        return result


class ConfigSyntaxError(Exception):
    def __init__(self, message: str, filename: str = "", lineno: int = 0):
        self.filename = filename
        self.lineno = lineno
        loc = ""
        if filename:
            loc = f"{filename}:"
        if lineno:
            loc += f"{lineno}:"
        if loc:
            message = f"{loc} {message}"
        super().__init__(message)
