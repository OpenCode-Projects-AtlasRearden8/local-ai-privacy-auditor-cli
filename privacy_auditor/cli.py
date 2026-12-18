"""Command-line interface for the local AI privacy auditor."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from privacy_auditor.config import AuditorConfig
from privacy_auditor.report import generate_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="privacy-auditor",
        description="Audit local AI setups for privacy risks and emit a Markdown report.",
    )
    parser.add_argument(
        "-c", "--config",
        help="Path to JSON configuration file (defaults to built-in local endpoints).",
    )
    parser.add_argument(
        "-o", "--output",
        help="Write the Markdown report to this file (default: stdout).",
    )
    parser.add_argument(
        "-e", "--endpoint",
        action="append",
        help="Add an OpenAI-compatible endpoint as NAME=URL (repeatable).",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Include all severity levels in output.",
    )
    return parser


def parse_endpoints(values: Optional[Sequence[str]]) -> list[dict]:
    endpoints = []
    for value in values or []:
        if "=" not in value:
            continue
        name, url = value.split("=", 1)
        endpoints.append({"name": name.strip(), "url": url.strip()})
    return endpoints


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = AuditorConfig.from_file(args.config or "")
    if parse_endpoints(args.endpoint):
        config.endpoints = [
            __import__("privacy_auditor.config", fromlist=["EndpointConfig"]).EndpointConfig(
                name=e["name"], url=e["url"]
            )
            for e in parse_endpoints(args.endpoint)
        ]

    report = generate_report(config)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(report)
        print(f"Report written to {args.output}")
    else:
        print(report)

    return 0


if __name__ == "__main__":
    sys.exit(main())
