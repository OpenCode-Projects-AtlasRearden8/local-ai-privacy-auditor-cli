"""Filesystem access checks for local AI setups."""

from __future__ import annotations

import os
import stat
from typing import Iterable

from privacy_auditor.config import AuditorConfig
from privacy_auditor.finding import Finding

# Directories commonly used by local AI tools.
AI_DIRS = (
    ".ollama",
    ".lmstudio",
    ".cache/huggingface",
    ".cache/llama",
    ".local/share/ollama",
)

# Log files that may record prompts and responses.
LOG_NAMES = ("ollama.log", "lmstudio.log", "server.log", "debug.log", "output.log")


def _iter_files(root: str, max_depth: int = 3) -> Iterable[str]:
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath[len(root):].count(os.sep)
        if depth > max_depth:
            dirnames.clear()
            continue
        for name in filenames:
            yield os.path.join(dirpath, name)


def _is_world_readable(path: str) -> bool:
    try:
        mode = os.stat(path).st_mode
    except OSError:
        return False
    return bool(mode & stat.S_IROTH)


def check_filesystem(config: AuditorConfig) -> list[Finding]:
    """Check file permissions and locations of AI data and logs.

    Reports overly permissive files and log files that may contain prompts.
    """
    findings: list[Finding] = []
    home = os.path.expanduser("~")

    for rel_dir in AI_DIRS:
        target = os.path.join(home, rel_dir)
        if not os.path.isdir(target):
            continue
        for path in _iter_files(target):
            if _is_world_readable(path):
                findings.append(
                    Finding(
                        category="filesystem",
                        severity="medium",
                        title=f"World-readable AI file: {path}",
                        description=(
                            f"{path} is readable by all users on the system, which "
                            "may expose model data or logs."
                        ),
                        recommendation=(
                            f"Restrict permissions: chmod 600 {path}"
                        ),
                    )
                )

    # Look for log files under AI directories that may capture prompts.
    for rel_dir in AI_DIRS:
        target = os.path.join(home, rel_dir)
        if not os.path.isdir(target):
            continue
        for path in _iter_files(target):
            if os.path.basename(path).lower() in LOG_NAMES:
                findings.append(
                    Finding(
                        category="filesystem",
                        severity="medium",
                        title=f"AI log file may contain prompts: {path}",
                        description=(
                            f"Log file {path} may record prompts, responses, or "
                            "other sensitive inputs."
                        ),
                        recommendation=(
                            "Review log contents, rotate or delete sensitive logs, "
                            "and disable verbose request logging if available."
                        ),
                    )
                )

    return findings
