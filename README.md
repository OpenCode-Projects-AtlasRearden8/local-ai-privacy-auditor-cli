# Local AI Privacy Auditor

A beginner-friendly command-line tool that audits local AI setups for privacy
risks — model telemetry, network calls, file access, and logging — and produces
a Markdown report with practical hardening steps. Built by Asdale Dynamics, LLC
for privacy-conscious developers, researchers, healthcare workers, and
small-business owners running local LLMs on their own machines.

## What it does

Local AI Privacy Auditor scans your local AI configuration and reports on:

- **Telemetry** — config keys and remote endpoints that may send usage data off-device
- **Network calls** — non-localhost endpoints and unexpected listening servers
- **File access** — world-readable AI data and log files that may capture prompts
- **Logging** — log files that may record prompts, completions, or responses

For each finding it shows severity, category, description, and a concrete
recommendation, followed by a general hardening checklist.

## Installation

```bash
# Clone or download this repository, then:
pip install .
```

Or run directly from source:

```bash
python -m privacy_auditor
```

## Usage

Run the audit with the built-in local endpoints (Ollama, LM Studio, Text
Generation WebUI):

```bash
privacy-auditor
```

Write the Markdown report to a file:

```bash
privacy-auditor -o audit-report.md
```

Use a custom configuration file:

```bash
privacy-auditor -c config.json
```

Add extra OpenAI-compatible endpoints:

```bash
privacy-auditor -e ollama=http://localhost:11434 -e local=http://127.0.0.1:1234
```

Example `config.json`:

```json
{
  "endpoints": [
    {"name": "ollama", "url": "http://localhost:11434"},
    {"name": "lmstudio", "url": "http://localhost:1234"}
  ],
  "check_telemetry": true,
  "check_network": true,
  "check_filesystem": true,
  "check_logging": true,
  "report_format": "markdown"
}
```

The tool works offline and reads no API keys. It never sends data to external
services.

## Example report

```markdown
# Local AI Privacy Audit Report

Generated: 2026-12-18 12:00 UTC

## Summary

- Findings: 2
- Endpoints configured: 1

| Severity | Count |
|----------|-------|
| Critical | 0 |
| High     | 1 |
| Medium   | 1 |
| Low      | 0 |
| Info     | 0 |

## Endpoints

- ollama: http://localhost:11434

## Findings

## 🟠 Non-local endpoint configured: remote

**Severity:** High
**Category:** telemetry

Endpoint remote (https://api.example.com/v1) is not a local address. Queries may leave the device.

**Recommendation:** Reconfigure the endpoint to a local address (e.g.
http://localhost:11434) unless remote access is explicitly required and approved.

...

## Hardening steps

1. Point all model endpoints at local addresses (localhost/127.0.0.1).
2. Disable telemetry, analytics, and usage reporting in model-server settings.
3. Restrict permissions on AI data and log files (chmod 600).
4. Review and prune logs that may capture prompts or responses.
5. Confirm firewall/proxy rules keep traffic on-device.
```

## Tests

Run the test suite offline with pytest:

```bash
pip install pytest
pytest
```

## About

Local AI Privacy Auditor is published by Asdale Dynamics, LLC, a beginner-friendly
AI education and tools company founded by Dylan Asdale, a registered nurse turned
AI author. Learn more at dylanasdale.github.io and in The Massive AI Manual.

This tool provides education only and is not a substitute for professional
security or medical review.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.
