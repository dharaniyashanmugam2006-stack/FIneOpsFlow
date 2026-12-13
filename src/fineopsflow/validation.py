"""Validation rules for the confirmed-only FOCUS 1.2 output.

Every check returns a structured result so the CLI/report can show exactly what
was verified. Checks never "repair" data: they either pass, or fail with a
human-readable detail string.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Sequence

from . import config
from .mappings import CONFIRMED_MAPPINGS
from .transform import parse_tag_string


@dataclass
class Check:
    id: str
    name: str
    passed: bool
    detail: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def _first_mismatches(
    source_rows: Sequence[dict[str, str]],
    output_rows: Sequence[dict[str, str]],
    source_col: str,
    focus_col: str,
    limit: int = 3,
) -> list[str]:
    """Return up to ``limit`` row-level mismatch descriptions."""
    problems: list[str] = []
    for idx, (src, out) in enumerate(zip(source_rows, output_rows)):
        if src[source_col] != out[focus_col]:
            problems.append(
                f"row {idx}: {focus_col}={out[focus_col]!r} "
                f"!= {source_col}={src[source_col]!r}"
            )
            if len(problems) >= limit:
                break
    return problems


def _decimal(text: str) -> Decimal:
    try:
        return Decimal(text)
    except InvalidOperation as exc:  # pragma: no cover - defensive
        raise ValueError(f"not a decimal value: {text!r}") from exc


def validate(
    source_rows: Sequence[dict[str, str]],
    output_rows: Sequence[dict[str, str]],
    output_columns: Sequence[str],
    source_sha_before: str,
    source_sha_after: str,
    expected_rows: int | None = None,
) -> list[Check]:
    """Run all validation rules and return the results."""
    expected_rows = config.EXPECTED_ROWS if expected_rows is None else expected_rows
    checks: list[Check] = []

    def add(check_id: str, name: str, passed: bool, detail: str) -> None:
        checks.append(Check(check_id, name, passed, detail))

    # --- Structural checks -------------------------------------------------
    add(
        "V-01",
        "Source row count",
        len(source_rows) == expected_rows,
        f"expected {expected_rows}, read {len(source_rows)}",
    )
    add(
        "V-02",
        "Output row count",
        len(output_rows) == expected_rows,
        f"expected {expected_rows}, written {len(output_rows)}",
    )

    actual_columns = list(output_columns)
    add(
        "V-03",
        "Output columns exactly as configured",
        actual_columns == config.OUTPUT_COLUMNS,
        f"{len(actual_columns)} columns: {actual_columns}",
    )

    # --- Null / placeholder checks ----------------------------------------
    null_counts = {
        col: sum(1 for row in output_rows if row.get(col) in (None, ""))
        for col in config.OUTPUT_COLUMNS
    }
    bad_nulls = {c: n for c, n in null_counts.items() if n}
    add(
        "V-04",
        "No null or empty values in mapped columns",
        not bad_nulls,
        "all 10 columns fully populated" if not bad_nulls else f"nulls found: {bad_nulls}",
    )

    placeholders: dict[str, int] = {}
    for col in config.OUTPUT_COLUMNS:
        hits = sum(1 for row in output_rows if row.get(col) in config.FORBIDDEN_PLACEHOLDERS)
        if hits:
            placeholders[col] = hits
    add(
        "V-05",
        "No placeholder values (no invented data)",
        not placeholders,
        "no placeholder tokens found" if not placeholders else f"placeholders: {placeholders}",
    )

    # --- Domain checks -----------------------------------------------------
    provider_domain = {"AWS", "Azure", "GCP"}
    providers = {row["Provider"] for row in output_rows}
    source_providers = {row["cloud_provider"] for row in source_rows}
    add(
        "V-06",
        "Provider values preserved and within expected domain",
        providers == source_providers and providers.issubset(provider_domain),
        f"distinct providers: {sorted(providers)}",
    )

    currencies = {row["BillingCurrency"] for row in output_rows}
    add(
        "V-07",
        "BillingCurrency is ISO-4217 USD everywhere",
        currencies == {"USD"},
        f"distinct currencies: {sorted(currencies)}",
    )

    accounts = {row["BillingAccountId"] for row in output_rows}
    source_accounts = {row["account_id"] for row in source_rows}
    add(
        "V-08",
        "BillingAccountId cardinality matches source",
        accounts == source_accounts,
        f"{len(accounts)} distinct account ids: {sorted(accounts)}",
    )

    # --- Row-level fidelity for identity mappings -------------------------
    identity_problems: list[str] = []
    identity_checked = 0
    for mapping in CONFIRMED_MAPPINGS:
        if mapping.transform != "identity":
            continue
        identity_checked += 1
        identity_problems.extend(
            _first_mismatches(source_rows, output_rows, mapping.source_column, mapping.focus_field)
        )
    add(
        "V-09",
        "Identity mappings are byte-identical to source",
        not identity_problems,
        f"{identity_checked} columns checked"
        if not identity_problems
        else "; ".join(identity_problems[:5]),
    )

    # --- Cost / quantity fidelity -----------------------------------------
    list_cost_mismatch = sum(
        1 for s, o in zip(source_rows, output_rows) if s["list_cost"] != o["ListCost"]
    )
    source_list_sum = sum((_decimal(s["list_cost"]) for s in source_rows), Decimal(0))
    output_list_sum = sum((_decimal(o["ListCost"]) for o in output_rows), Decimal(0))
    list_cost_ok = (
        list_cost_mismatch == 0 and abs(source_list_sum - output_list_sum) <= Decimal("0.01")
    )
    add(
        "V-10",
        "ListCost preserves exact decimal text and totals",
        list_cost_ok,
        f"row mismatches={list_cost_mismatch}; "
        f"source sum={source_list_sum} output sum={output_list_sum}",
    )

    quantities = [_decimal(o["ConsumedQuantity"]) for o in output_rows]
    qty_mismatch = sum(
        1 for s, o in zip(source_rows, output_rows) if s["usage_quantity"] != o["ConsumedQuantity"]
    )
    qty_min, qty_max = min(quantities), max(quantities)
    qty_mean = (sum(quantities, Decimal(0)) / Decimal(len(quantities))).quantize(Decimal("0.0001"))
    add(
        "V-11",
        "ConsumedQuantity preserves exact decimal text",
        qty_mismatch == 0,
        f"row mismatches={qty_mismatch}; min={qty_min} max={qty_max} mean={qty_mean}",
    )

    # --- Tags integrity ----------------------------------------------------
    tag_errors: list[str] = []
    tag_key_counts: set[int] = set()
    for idx, (src, out) in enumerate(zip(source_rows, output_rows)):
        try:
            parsed_out = json.loads(out["Tags"])
        except json.JSONDecodeError as exc:
            tag_errors.append(f"row {idx}: invalid JSON ({exc})")
            continue
        try:
            parsed_src = parse_tag_string(src["tags"])
        except ValueError as exc:  # pragma: no cover - source is clean
            tag_errors.append(f"row {idx}: source parse error ({exc})")
            continue
        if parsed_out != parsed_src:
            tag_errors.append(f"row {idx}: tag content differs from source")
        tag_key_counts.add(len(parsed_out))
        if len(tag_errors) >= 3:
            break
    add(
        "V-12",
        "Tags are valid JSON and preserve source key/value pairs",
        not tag_errors,
        f"all {len(output_rows)} rows parsed; distinct key counts={sorted(tag_key_counts)}"
        if not tag_errors
        else "; ".join(tag_errors),
    )

    # --- Raw dataset integrity --------------------------------------------
    add(
        "V-13",
        "Raw dataset SHA-256 unchanged during the run",
        source_sha_before == source_sha_after,
        f"before={source_sha_before} after={source_sha_after}",
    )

    # --- Baseline regression guards (full dataset only) -------------------
    if expected_rows == config.EXPECTED_ROWS:
        sha_matches_baseline = (
            source_sha_before.lower() == config.EXPECTED_SOURCE_SHA256.lower()
        )
        add(
            "V-14",
            "Aggregate baselines match Phase 1 measurements",
            sha_matches_baseline
            and abs(source_list_sum - Decimal(config.BASELINE_LIST_COST_SUM)) <= Decimal("0.01")
            and qty_min == Decimal(config.BASELINE_QUANTITY_MIN)
            and qty_max == Decimal(config.BASELINE_QUANTITY_MAX)
            and abs(qty_mean - Decimal(config.BASELINE_QUANTITY_MEAN)) <= Decimal("0.001"),
            f"sha_matches_baseline={sha_matches_baseline}; "
            f"list_cost_sum={source_list_sum} qty_min={qty_min} "
            f"qty_max={qty_max} qty_mean={qty_mean}",
        )

    return checks


def summarise(checks: Iterable[Check]) -> dict[str, int]:
    checks = list(checks)
    passed = sum(1 for c in checks if c.passed)
    return {"total": len(checks), "passed": passed, "failed": len(checks) - passed}
