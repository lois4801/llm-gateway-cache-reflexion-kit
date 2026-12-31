"""Command-Line Interface for llm-gateway-cache-reflexion-kit."""

from __future__ import annotations

import argparse
import json
import sys

from .audit import run_audit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="llm-gateway-kit", description="LLM Gateway, Cache, Reflexion & OTel audit CLI.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("audit", help="Run the built-in end-to-end verification audit and emit JSON.")
    args = parser.parse_args(argv)

    if args.command in (None, "audit"):
        report = run_audit()
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 2
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
