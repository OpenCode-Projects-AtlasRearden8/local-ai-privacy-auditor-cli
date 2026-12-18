"""Finding data model for audit results."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Finding:
    """A single privacy risk finding from an audit check."""

    category: str
    severity: str  # low, medium, high, critical
    title: str
    description: str
    recommendation: str

    def to_markdown(self) -> str:
        return (
            f"### {self.title}\n"
            f"- **Category:** {self.category}\n"
            f"- **Severity:** {self.severity}\n"
            f"- **Description:** {self.description}\n"
            f"- **Recommendation:** {self.recommendation}\n"
        )
