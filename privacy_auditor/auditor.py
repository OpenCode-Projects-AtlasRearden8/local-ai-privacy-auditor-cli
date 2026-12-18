"""Core auditing engine."""

from __future__ import annotations

from typing import Iterable

from privacy_auditor.checks import filesystem, logging, network, telemetry
from privacy_auditor.config import AuditorConfig
from privacy_auditor.finding import Finding


def run_audit(config: AuditorConfig, roots: tuple[str, ...] = ()) -> list[Finding]:
    """Run all enabled checks and return findings.

    Args:
        config: Auditor configuration.
        roots: Directory roots for filesystem/logging scans.
    """
    findings: list[Finding] = []

    if config.check_telemetry:
        findings.extend(telemetry.check_telemetry(config, roots))
    if config.check_network:
        findings.extend(network.check_network(config))
    if config.check_filesystem:
        findings.extend(filesystem.check_filesystem(config))
    if config.check_logging:
        findings.extend(logging.check_logging(config))

    # Sort by severity then category for a stable, readable report.
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}

    def sort_key(f: Finding):
        return (
            severity_order.get(f.severity, 5),
            f.category,
            f.title,
        )

    findings.sort(key=sort_key)
    return findings
