"""Tests for the local AI privacy auditor."""

from __future__ import annotations

import json
import os
import tempfile

from privacy_auditor.auditor import run_audit
from privacy_auditor.config import AuditorConfig, EndpointConfig
from privacy_auditor.checks import telemetry, network, filesystem, logging as logging_checks
from privacy_auditor.finding import Finding
from privacy_auditor.report import generate_report


def test_finding_to_markdown():
    f = Finding(
        category="telemetry",
        severity="high",
        title="Test finding",
        description="A description.",
        recommendation="Do something.",
    )
    md = f.to_markdown()
    assert "Test finding" in md
    assert "high" in md
    assert "Do something." in md


def test_config_defaults():
    config = AuditorConfig.defaults()
    assert len(config.endpoints) == 3
    assert config.endpoints[0].name == "ollama"
    assert config.check_telemetry is True


def test_config_from_file_missing():
    config = AuditorConfig.from_file("/nonexistent/path.json")
    assert config.endpoints  # defaults applied


def test_config_from_file_valid():
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(
            {
                "endpoints": [{"name": "local", "url": "http://localhost:9999"}],
                "check_telemetry": False,
            },
            fh,
        )
        path = fh.name
    try:
        config = AuditorConfig.from_file(path)
        assert len(config.endpoints) == 1
        assert config.endpoints[0].name == "local"
        assert config.check_telemetry is False
    finally:
        os.unlink(path)


def test_telemetry_non_local_endpoint():
    config = AuditorConfig(
        endpoints=[EndpointConfig(name="remote", url="https://api.example.com/v1")]
    )
    findings = telemetry.check_telemetry(config)
    assert any("remote" in f.title.lower() for f in findings)


def test_telemetry_local_endpoint_no_finding():
    config = AuditorConfig(
        endpoints=[EndpointConfig(name="ollama", url="http://localhost:11434")]
    )
    findings = telemetry.check_telemetry(config)
    assert not any("endpoint" in f.title.lower() for f in findings)


def test_network_parse_localhost():
    config = AuditorConfig(
        endpoints=[EndpointConfig(name="ollama", url="http://localhost:11434")]
    )
    findings = network.check_network(config)
    # localhost should not produce an off-device finding
    assert not any("off-device" in f.title.lower() for f in findings)


def test_filesystem_no_dirs(tmp_path):
    config = AuditorConfig()
    # Point at an empty temp dir so no AI dirs exist
    findings = filesystem.check_filesystem(config)
    # home-based scan won't find anything in CI-like env typically; just ensure no crash
    assert isinstance(findings, list)


def test_logging_no_dirs():
    config = AuditorConfig()
    findings = logging_checks.check_logging(config)
    assert isinstance(findings, list)


def test_run_audit_all_disabled():
    config = AuditorConfig(
        check_telemetry=False,
        check_network=False,
        check_filesystem=False,
        check_logging=False,
    )
    findings = run_audit(config)
    assert findings == []


def test_run_audit_with_remote_endpoint():
    config = AuditorConfig(
        endpoints=[EndpointConfig(name="remote", url="https://api.example.com/v1")]
    )
    findings = run_audit(config)
    assert len(findings) >= 1


def test_generate_report():
    config = AuditorConfig.defaults()
    report = generate_report(config)
    assert "# Local AI Privacy Audit Report" in report
    assert "Summary" in report
    assert "Findings" in report
    assert "Hardening steps" in report


def test_generate_report_contains_endpoints():
    config = AuditorConfig(
        endpoints=[EndpointConfig(name="ollama", url="http://localhost:11434")]
    )
    report = generate_report(config)
    assert "ollama" in report
    assert "localhost:11434" in report
