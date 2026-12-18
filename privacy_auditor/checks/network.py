"""Network call checks for local AI setups."""

from __future__ import annotations

import os
import socket
from typing import Iterable

from privacy_auditor.config import AuditorConfig, EndpointConfig
from privacy_auditor.finding import Finding

# Ports commonly used by local AI model servers.
AI_PORTS = (11434, 1234, 7860, 8000, 8080, 5000)


def _port_open(host: str, port: int, timeout: float = 0.3) -> bool:
    """Return True if a TCP port is open on host."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def check_network(config: AuditorConfig) -> list[Finding]:
    """Inspect configured endpoints for reachability and non-local addresses.

    This check is passive: it probes configured ports briefly and reports
    endpoints that are reachable or point off-device. It does not capture or
    inspect payload contents.
    """
    findings: list[Finding] = []

    for endpoint in config.endpoints:
        url = endpoint.url.strip()
        if not url:
            continue
        # Extract host and port crudely (supports http://host:port).
        host = url
        port = 80
        for prefix in ("http://", "https://"):
            if host.startswith(prefix):
                host = host[len(prefix):]
                break
        if "/" in host:
            host = host.split("/", 1)[0]
        if ":" in host:
            host, port_part = host.rsplit(":", 1)
            try:
                port = int(port_part)
            except ValueError:
                port = 80

        is_local = any(local in url.lower() for local in ("localhost", "127.0.0.1", "0.0.0.0", "::1"))
        reachable = _port_open(host, port)

        if not is_local:
            findings.append(
                Finding(
                    category="network",
                    severity="high",
                    title=f"Endpoint {endpoint.name} reaches off-device",
                    description=(
                        f"{endpoint.name} ({url}) is not a local address; model "
                        "queries and responses may traverse the network."
                    ),
                    recommendation=(
                        "Switch to a local OpenAI-compatible endpoint or confirm "
                        "the remote endpoint is required and trusted."
                    ),
                )
            )
        elif reachable:
            findings.append(
                Finding(
                    category="network",
                    severity="info",
                    title=f"Local endpoint {endpoint.name} is reachable",
                    description=(
                        f"{endpoint.name} ({url}) is reachable on port {port}. "
                        "Confirm no outbound proxy forwards traffic off-device."
                    ),
                    recommendation=(
                        "Review proxy/firewall rules to ensure traffic stays "
                        "on the local device."
                    ),
                )
            )

    # Scan common AI ports on localhost for unexpected servers.
    for port in AI_PORTS:
        if _port_open("127.0.0.1", port):
            configured = any(
                str(port) in ep.url for ep in config.endpoints if ep.url
            )
            if not configured:
                findings.append(
                    Finding(
                        category="network",
                        severity="low",
                        title=f"Unconfigured AI server on port {port}",
                        description=(
                            f"A service is listening on localhost:{port} but is not "
                            "listed in the configured endpoints."
                        ),
                        recommendation=(
                            "Identify the service and add it to the endpoint config "
                            "or stop it if it is not needed."
                        ),
                    )
                )

    return findings
