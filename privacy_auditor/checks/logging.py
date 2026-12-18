"""Logging checks for local AI setups."""

from __future__ import annotations

import os
from typing import Iterable

from privacy_auditor.config import AuditorConfig
from privacy_auditor.finding import Finding

LOG_KEYWORDS = ("prompt", "completion", "response", "request", "input", "message")
LOG_EXTENSIONS = (".log", ".txt", ".jsonl", ".ndjson")


def _iter_log_files(root: str) -> Iterable[str]:
    for dirpath, _dirnames, filenames in os.walk(root):
        depth = dirpath[len(root):].count(os.sep)
        if depth > 3:
            continue
        for name in filenames:
            if name.lower().endswith(LOG_EXTENSIONS):
                yield os.path.join(dirpath, name)


def check_logging(config: AuditorConfig) -> list[Finding]:
    """Inspect log files for sensitive prompt/response content.

    This check reads log files under common AI directories and flags files that
    appear to record user prompts or model completions.
    """
    findings: list[Finding] = []
    home = os.path.expanduser("~")

    scan_roots = [
        os.path.join(home, d) for d in (".ollama", ".lmstudio", ".cache", ".local")
    ]

    for root in scan_roots:
        if not os.path.isdir(root):
            continue
        for path in _iter_log_files(root):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as handle:
                    content = handle.read()
            except OSError:
                continue
            lowered = content.lower()
            if any(keyword in lowered for keyword in LOG_KEYWORDS) and len(content) > 0:
                findings.append(
                    Finding(
                        category="logging",
                        severity="medium",
                        title=f"Log may contain sensitive input/output: {path}",
                        description=(
                            f"{path} contains prompt/response-related keywords and "
                            "may capture user data."
                        ),
                        recommendation=(
                            "Review and prune the log file, disable verbose "
                            "logging, and exclude it from backups/sync."
                        ),
                    )
                )

    return findings
