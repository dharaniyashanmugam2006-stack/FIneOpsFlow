"""Pipeline: raw CSV -> confirmed FOCUS 1.2 projection + validation report.

Guarantees:
  * the raw CSV is only ever opened for reading;
  * output is written atomically inside data/processed/;
  * the run fails loudly if any validation rule breaks.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from . import config
from .mappings import CONFIRMED_MAPPINGS, LIMITATIONS, UNRESOLVED_MANDATORY_FIELDS
from .transform import apply_transform
from .validation import Check, summarise, validate


# --- Helpers ---------------------------------------------------------------

def sha256_of(path: Path) -> str:
    """Return the SHA-256 hex digest of a file, read in binary chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _display_path(path: Path) -> str:
    """Return a project-relative path when possible, else the absolute path."""
    try:
        return str(path.resolve().relative_to(config.PROJECT_ROOT))
    except ValueError:
        return str(path.resolve())


def read_source(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    """Read the raw CSV as text (never converts numbers to floats)."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]

    missing = [c for c in config.REQUIRED_SOURCE_COLUMNS if c not in fieldnames]
    if missing:
        raise ValueError(f"source CSV is missing required columns: {missing}")
    return rows, fieldnames


def build_output_rows(source_rows: Sequence[dict[str, str]]) -> list[dict[str, str]]:
    """Apply the confirmed mappings to every source row."""
    output: list[dict[str, str]] = []
    for row in source_rows:
        mapped: dict[str, str] = {}
        for mapping in CONFIRMED_MAPPINGS:
            mapped[mapping.focus_field] = apply_transform(
                mapping.transform, row[mapping.source_column]
            )
        output.append(mapped)
    return output


def write_csv_atomic(rows: Sequence[dict[str, str]], path: Path) -> None:
    """Write rows as CSV, replacing the destination atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(path.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=config.OUTPUT_COLUMNS,
            lineterminator="\n",
            quoting=csv.QUOTE_MINIMAL,
        )
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp_path, path)


# --- Reporting -------------------------------------------------------------

def _render_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# FOCUS 1.2 - Confirmed Mappings Validation Report")
    lines.append("")
    lines.append(f"**Generated (UTC):** {report['generated_at_utc']}")
    lines.append(f"**FOCUS version targeted:** {report['focus_version']}")
    lines.append(f"**Implementation mode:** {report['mode']}")
    lines.append("")
    lines.append("> **This is a partial projection, not a compliant FOCUS 1.2 dataset.**")
    lines.append("> Mandatory fields listed in section 4 are intentionally absent.")
    lines.append("")
    lines.append("## 1. Execution summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Input rows | {report['input']['rows']:,} |")
    lines.append(f"| Output rows | {report['output']['rows']:,} |")
    lines.append(f"| Output columns | {report['output']['columns']} |")
    lines.append(f"| Input SHA-256 | `{report['input']['sha256']}` |")
    lines.append(f"| Output SHA-256 | `{report['output']['sha256']}` |")
    lines.append(
        f"| Checks passed | {report['summary']['passed']} / {report['summary']['total']} |"
    )
    lines.append(f"| Checks failed | {report['summary']['failed']} |")
    lines.append("")
    lines.append("## 2. Validation results")
    lines.append("")
    lines.append("| ID | Check | Result | Detail |")
    lines.append("|---|---|---|---|")
    for check in report["checks"]:
        status = "PASS" if check["passed"] else "**FAIL**"
        detail = check["detail"].replace("|", "\\|")
        lines.append(f"| {check['id']} | {check['name']} | {status} | {detail} |")
    lines.append("")
    lines.append("## 3. Implemented mappings (10 confirmed)")
    lines.append("")
    lines.append("| FOCUS 1.2 field | Source column | Level | Notes |")
    lines.append("|---|---|---|---|")
    for mapping in report["implemented_mappings"]:
        lines.append(
            f"| `{mapping['focus_field']}` | `{mapping['source_column']}` | "
            f"{mapping['focus_level']} | {mapping['notes']} |"
        )
    lines.append("")
    lines.append("## 4. Mandatory FOCUS 1.2 fields NOT implemented")
    lines.append("")
    lines.append("| Field | Status | Reason |")
    lines.append("|---|---|---|")
    for item in report["unresolved_mandatory"]:
        lines.append(f"| `{item['field']}` | {item['status']} | {item['reason']} |")
    lines.append("")
    lines.append("## 5. Known limitations")
    lines.append("")
    for item in report["limitations"]:
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def _write_report(report: dict[str, Any]) -> None:
    config.REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    config.REPORT_JSON.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    config.REPORT_MD.write_text(_render_markdown(report), encoding="utf-8")


# --- Entry point -----------------------------------------------------------

def run(
    input_path: Path | None = None,
    output_path: Path | None = None,
    expected_rows: int | None = None,
    write_reports: bool = True,
) -> dict[str, Any]:
    """Execute the standardisation pipeline and return the report dict."""
    input_path = Path(input_path or config.RAW_CSV)
    output_path = Path(output_path or config.OUTPUT_CSV)
    expected_rows = config.EXPECTED_ROWS if expected_rows is None else expected_rows

    sha_before = sha256_of(input_path)
    source_rows, source_columns = read_source(input_path)

    output_rows = build_output_rows(source_rows)
    write_csv_atomic(output_rows, output_path)
    sha_after = sha256_of(input_path)

    checks: list[Check] = validate(
        source_rows=source_rows,
        output_rows=output_rows,
        output_columns=config.OUTPUT_COLUMNS,
        source_sha_before=sha_before,
        source_sha_after=sha_after,
        expected_rows=expected_rows,
    )

    # Determinism: rebuild and compare the produced bytes.
    reference_sha = sha256_of(output_path)
    tmp_check = output_path.with_name(output_path.name + ".determinism.tmp")
    write_csv_atomic(build_output_rows(source_rows), tmp_check)
    rebuilt_sha = sha256_of(tmp_check)
    tmp_check.unlink()
    checks.append(
        Check(
            "V-15",
            "Deterministic output (repeat run is byte-identical)",
            reference_sha == rebuilt_sha,
            f"first={reference_sha[:16]}... second={rebuilt_sha[:16]}...",
        )
    )

    report: dict[str, Any] = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "focus_version": config.FOCUS_VERSION,
        "mode": config.IMPLEMENTATION_MODE,
        "input": {
            "path": _display_path(input_path),
            "rows": len(source_rows),
            "columns": len(source_columns),
            "sha256": sha_before,
        },
        "output": {
            "path": _display_path(output_path),
            "rows": len(output_rows),
            "columns": len(config.OUTPUT_COLUMNS),
            "sha256": reference_sha,
        },
        "checks": [c.as_dict() for c in checks],
        "summary": summarise(checks),
        "implemented_mappings": [
            {
                "focus_field": m.focus_field,
                "source_column": m.source_column,
                "focus_level": m.focus_level,
                "notes": m.notes,
            }
            for m in CONFIRMED_MAPPINGS
        ],
        "unresolved_mandatory": list(UNRESOLVED_MANDATORY_FIELDS),
        "limitations": list(LIMITATIONS),
        "complete_focus_compliance": False,
    }

    if write_reports:
        _write_report(report)
    return report


def print_summary(report: dict[str, Any]) -> None:
    """Print a compact console summary."""
    print(f"FOCUS version     : {report['focus_version']}")
    print(f"Mode              : {report['mode']}")
    print(f"Input rows        : {report['input']['rows']:,}")
    print(f"Output rows       : {report['output']['rows']:,}")
    print(f"Output columns    : {report['output']['columns']}")
    print(f"Output file       : {report['output']['path']}")
    print(f"Output SHA-256    : {report['output']['sha256']}")
    print(f"Checks            : {report['summary']['passed']}/{report['summary']['total']} passed")
    print("")
    for check in report["checks"]:
        print(f"  [{'PASS' if check['passed'] else 'FAIL'}] {check['id']} {check['name']} - {check['detail']}")
