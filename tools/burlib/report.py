"""Issues and reports shared by every check."""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass, field
from typing import Optional

SEVERITIES = ("error", "warning", "info")


@dataclass
class Issue:
    severity: str  # error | warning | info
    code: str
    path: str      # project-relative, "/" separators; "" for project-wide issues
    line: int
    message: str
    accepted: bool = False

    def format(self) -> str:
        where = f"{self.path}:{self.line}" if self.path else "(project)"
        tag = "accepted " + self.severity if self.accepted else self.severity
        return f"{where}: {tag} {self.code}: {self.message}"


@dataclass
class Report:
    issues: list[Issue] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    # unresolved references to names we could not look up (no vanilla files given)
    external: dict[str, set] = field(default_factory=dict)

    def add(self, severity: str, code: str, path: str, line: int, message: str) -> None:
        assert severity in SEVERITIES, severity
        self.issues.append(Issue(severity, code, path, line, message))

    def error(self, code: str, path: str, line: int, message: str) -> None:
        self.add("error", code, path, line, message)

    def warning(self, code: str, path: str, line: int, message: str) -> None:
        self.add("warning", code, path, line, message)

    def info(self, code: str, path: str, line: int, message: str) -> None:
        self.add("info", code, path, line, message)

    def unresolved(self, kind: str, name: str) -> None:
        self.external.setdefault(kind, set()).add(name)

    def apply_accepted(self, accepted: list[dict]) -> None:
        """Mark issues the owner accepted (validate_config.json "accepted")."""
        for issue in self.issues:
            for rule in accepted:
                if rule.get("code") not in (None, issue.code):
                    continue
                if "path" in rule and not fnmatch.fnmatch(issue.path, rule["path"]):
                    continue
                if "contains" in rule and rule["contains"] not in issue.message:
                    continue
                issue.accepted = True
                break

    def count(self, severity: str, include_accepted: bool = False) -> int:
        return sum(1 for i in self.issues
                   if i.severity == severity and (include_accepted or not i.accepted))

    def codes(self, severity: Optional[str] = None) -> list[str]:
        """Codes of the open (not accepted) issues, for tests."""
        return [i.code for i in self.issues
                if not i.accepted and (severity is None or i.severity == severity)]

    def sorted(self) -> list[Issue]:
        order = {s: n for n, s in enumerate(SEVERITIES)}
        return sorted(self.issues, key=lambda i: (order[i.severity], i.path, i.line, i.code))
