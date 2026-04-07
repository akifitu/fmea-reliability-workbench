"""CLI for the FMEA and Reliability Workbench project."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .analysis import analyze_dataset
from .data import load_dataset
from .export import export_reports


def build_parser() -> argparse.ArgumentParser:
    """Build the command line parser."""
    parser = argparse.ArgumentParser(
        prog="fmea-workbench",
        description="Analyze FMEA data and export reliability review artifacts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Run the FMEA analysis and export reports.")
    analyze_parser.add_argument("--data-dir", default="data", help="Directory containing JSON source files.")
    analyze_parser.add_argument("--export-dir", help="Directory where report artifacts should be written.")
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze":
        dataset = load_dataset(Path(args.data_dir))
        result = analyze_dataset(dataset)
        _print_summary(result)
        if args.export_dir:
            export_reports(result, Path(args.export_dir))
            print(f"Reports exported to: {args.export_dir}")
        return 1 if result.errors else 0

    parser.error("Unknown command.")
    return 2


def _print_summary(result) -> None:
    summary = result.summary
    print("FMEA summary")
    print(f"  Functions: {summary['function_count']}")
    print(f"  Requirements: {summary['requirement_count']}")
    print(f"  Failure modes: {summary['failure_mode_count']}")
    print(f"  Critical risks: {summary['critical_risk_count']}")
    print(f"  Highest initial risk: {summary['largest_risk_id']} ({summary['largest_risk_rpn']})")
    print(f"  Open or in-work items: {summary['open_count']}")
    print(f"  Errors: {summary['error_count']}")
    print(f"  Warnings: {summary['warning_count']}")
    if result.errors:
        print("Validation errors:")
        for message in result.errors:
            print(f"  - {message}")
    if result.warnings:
        print("Validation warnings:")
        for message in result.warnings:
            print(f"  - {message}")


if __name__ == "__main__":
    raise SystemExit(run())

