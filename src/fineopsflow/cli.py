"""Command-line entry point.

Usage (from the project root):

    $env:PYTHONPATH = "src"
    py -3.14 -m fineopsflow.cli

Exit code is 0 only when every validation check passes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import config, pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert the raw cloud cost CSV into the confirmed "
        "FOCUS 1.2 projection (partial, non-compliant by design)."
    )
    parser.add_argument("--input", type=Path, default=config.RAW_CSV, help="raw CSV (read-only)")
    parser.add_argument("--output", type=Path, default=config.OUTPUT_CSV, help="output CSV")
    parser.add_argument(
        "--expected-rows",
        type=int,
        default=config.EXPECTED_ROWS,
        help="expected row count (guards against silent row loss)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = pipeline.run(
        input_path=args.input,
        output_path=args.output,
        expected_rows=args.expected_rows,
    )
    pipeline.print_summary(report)
    return 0 if report["summary"]["failed"] == 0 else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
