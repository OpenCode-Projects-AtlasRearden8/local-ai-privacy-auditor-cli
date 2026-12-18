"""Tests for the finding data model."""

from privacy_auditor.finding import Finding


def test_finding_to_markdown_contains_severity():
    finding = Finding(
        category="telemetry",
        severity="high",
        title="Remote endpoint",
        description="Data leaves the device.",
        recommendation="Use localhost.",
    )
    md = finding.to_markdown()
    assert "Remote endpoint" in md
    assert "high" in md
    assert "Data leaves the device." in md
    assert "Use localhost." in md
