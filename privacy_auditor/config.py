"""Configuration loading for the privacy auditor."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field


@dataclass
class EndpointConfig:
    """A single OpenAI-compatible endpoint to audit."""

    name: str
    url: str


@dataclass
class AuditorConfig:
    """Runtime configuration for the privacy auditor."""

    endpoints: list[EndpointConfig] = field(default_factory=list)
    check_telemetry: bool = True
    check_network: bool = True
    check_filesystem: bool = True
    check_logging: bool = True
    report_format: str = "markdown"

    @classmethod
    def defaults(cls) -> "AuditorConfig":
        """Return configuration with common local AI endpoints."""
        return cls(
            endpoints=[
                EndpointConfig(name="ollama", url="http://localhost:11434"),
                EndpointConfig(name="lmstudio", url="http://localhost:1234"),
                EndpointConfig(name="textgen", url="http://localhost:7860"),
            ]
        )

    @classmethod
    def from_file(cls, path: str) -> "AuditorConfig":
        """Load configuration from a JSON file.

        Falls back to defaults if the file does not exist.
        """
        if not path or not os.path.exists(path):
            return cls.defaults()
        try:
            with open(path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError):
            return cls.defaults()

        endpoints = [
            EndpointConfig(name=item.get("name", "endpoint"), url=item.get("url", ""))
            for item in data.get("endpoints", [])
        ]
        return cls(
            endpoints=endpoints,
            check_telemetry=data.get("check_telemetry", True),
            check_network=data.get("check_network", True),
            check_filesystem=data.get("check_filesystem", True),
            check_logging=data.get("check_logging", True),
            report_format=data.get("report_format", "markdown"),
        )
