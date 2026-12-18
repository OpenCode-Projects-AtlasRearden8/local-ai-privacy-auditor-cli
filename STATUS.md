# STATUS.md

## What was built

A Python CLI tool (`privacy-auditor`) that audits local AI setups for privacy risks:

- **Telemetry scan** — detects config keys and remote endpoints that may send usage data off-device
- **Network scan** — probes configured OpenAI-compatible endpoints and unexpected listening servers
- **Filesystem check** — reports world-readable AI data and log files, and log files that may capture prompts/completions
- **Logging check** — inspects log files for prompt/response keywords that may capture sensitive input

Outputs a Markdown report with severity, category, description, and a concrete recommendation for each finding, followed by a hardening checklist.

### Files

- `privacy_auditor/` — package with `config.py`, `auditor.py`, `report.py`, `cli.py`, `finding.py`, and check modules (`telemetry.py`, `network.py`, `filesystem.py`, `logging.py`)
- `tests/` — 14 pytest tests covering the data model, config loading, telemetry checks, network checks, audit execution, and report generation
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — usage, installation, example report, test commands
- `idea.md` — the quality gate proposal that started this project

## How to run it

```bash
# Install
pip install .

# Run the audit with built-in local endpoints (Ollama, LM Studio, Text Generation WebUI)
privacy-auditor

# Write the Markdown report to a file
privacy-auditor -o audit-report.md

# Use a custom config file
privacy-auditor -c config.json

# Add extra OpenAI-compatible endpoints
privacy-auditor -e ollama=http://localhost:11434 -e local=http://127.0.0.1:1234
```

### From source

```bash
python3 -m privacy_auditor
python3 -m privacy_auditor -o report.md
```

### With pip-installed config

```bash
privacy-auditor --config /path/to/config.json
```

## Verification results

- **Test suite:** 14/14 tests pass offline with `pytest`
- **CLI invocation:** `privacy-auditor` and `python3 -m privacy_auditor` both start successfully and emit a valid Markdown report
- **Report format:** Contains Summary table, Endpoints section, Findings section (with severity icons), Hardening steps section, and generation metadata
- **No secrets:** Config defaults use only localhost addresses; no API keys or personal data are read or emitted
- **Offline-first:** All checks read local config/files only; network probing uses short timeouts and does not capture payloads

### Example report output

```markdown
# Local AI Privacy Audit Report

Generated: 2026-12-18 16:10 UTC

## Summary

- **Findings:** 5
- **Endpoints configured:** 3

| Severity | Count |
|----------|-------|
| Critical | 0 |
| High     | 0 |
| Medium   | 2 |
| Low      | 1 |
| Info     | 2 |

## Endpoints

- ollama: http://localhost:11434
- lmstudio: http://localhost:1234
- textgen: http://localhost:7860

## Findings

## 🟡 World-readable AI file: /home/box/.lmstudio/.internal/app-install-location.json

**Severity:** Medium
**Category:** filesystem

...

## Hardening steps

1. Point all model endpoints at local addresses (localhost/127.0.0.1).
2. Disable telemetry, analytics, and usage reporting in model-server settings.
3. Restrict permissions on AI data and log files (`chmod 600`).
4. Review and prune logs that may capture prompts or responses.
5. Confirm firewall/proxy rules keep traffic on-device.
```

## Known gaps

- Network probing only checks reachability; it does not capture or inspect payload contents, which would require elevated privileges and is out of scope for a privacy education tool
- Log file content inspection samples text heuristically (keyword matching); it does not perform full semantic analysis, which would require local NLP models
- Filesystem scan is limited to common AI directory paths under the user home; it does not scan arbitrary system paths to avoid excessive false positives
- No Windows support tested; path handling uses `os.path` which should be cross-platform but has not been verified on non-Linux
- The tool does not currently integrate with running process inspection (e.g., checking which model servers are active); it audits configuration and filesystem state