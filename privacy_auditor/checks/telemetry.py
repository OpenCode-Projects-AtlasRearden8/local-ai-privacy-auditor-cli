"""Telemetry checks for local AI setups."""

from __future__ import annotations

import os
from typing import Iterable

from privacy_auditor.config import AuditorConfig, EndpointConfig
from privacy_auditor.finding import Finding

# Common telemetry-related config keys and values that phone home.
TELEMETRY_KEYS = ("telemetry", "analytics", "usage_stats", "send_usage", "phone_home")
TELEMETRY_HOSTS = ("telemetry.", "analytics.", "usage.", "metrics.", "crashlytics")

# Files commonly associated with local AI tools that may carry telemetry settings.
CONFIG_FILES = (
    "config.yaml",
    "config.json",
    "settings.json",
    "ollama.conf",
    "lmstudio.json",
)


def _iter_config_files(root: str) -> Iterable[str]:
    """Yield config file paths under root (bounded depth)."""
    for dirpath, _dirnames, filenames in os.walk(root):
        depth = dirpath[len(root):].count(os.sep)
        if depth > 2:
            continue
        for name in filenames:
            if name in CONFIG_FILES or name.endswith((".json", ".yaml", ".yml", ".conf")):
                yield os.path.join(dirpath, name)


def _text_contains_telemetry(text: str) -> bool:
    lowered = text.lower()
    return any(key in lowered for key in TELEMETRY_KEYS) or any(
        host in lowered for host in TELEMETRY_HOSTS
    )


def check_telemetry(config: AuditorConfig, roots: tuple[str, ...] = ()) -> list[Finding]:
    """Scan configuration files for telemetry that may leak data off-device.

    Args:
        config: Auditor configuration.
        roots: Directory roots to scan for config files. Defaults to the user
            home directory and common AI tool directories.
    """
    findings: list[Finding] = []
    scan_roots = list(roots) or (
        os.path.expanduser("~"),
        os.path.expanduser("~/.ollama"),
        os.path.expanduser("~/.lmstudio"),
    )

    for root in scan_roots:
        if not os.path.isdir(root):
            continue
        for path in _iter_config_files(root):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as handle:
                    content = handle.read()
            except OSError:
                continue
            if _text_contains_telemetry(content):
                findings.append(
                    Finding(
                        category="telemetry",
                        severity="medium",
                        title=f"Possible telemetry enabled in {os.path.basename(path)}",
                        description=(
                            f"Configuration file {path} contains telemetry-related keys "
                            f"or remote hosts that may send usage data off-device."
                        ),
                        recommendation=(
                            "Review the file and disable telemetry/analytics options, "
                            "then restart the model server."
                        ),
                    )
                )

    # Check configured endpoints for non-localhost URLs that may phone home.
    for endpoint in config.endpoints:
        url = endpoint.url.lower()
        if url and not any(
            local in url for local in ("localhost", "127.0.0.1", "0.0.0.0", "::1")
        ):
            findings.append(
                Finding(
                    category="telemetry",
                    severity="high",
                    title=f"Non-local endpoint configured: {endpoint.name}",
                    description=(
                        f"Endpoint {endpoint.name} points to {endpoint.url}, which is "
                        "not a local address. Queries may leave the device."
                    ),
                    recommendation=(
                        "Reconfigure the endpoint to a local address (e.g. "
                        "http://localhost:11434) unless remote access is explicitly "
                        "required and approved."
                    ),
                )
            )

    return findings
