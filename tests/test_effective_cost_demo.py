from decimal import Decimal

import pytest

from fineopsflow.effective_cost_demo import allocate_effective_cost


def test_proportional_allocation():
    usage = [
        {"charge_id": "USAGE-001", "pricing_quantity": "40"},
        {"charge_id": "USAGE-002", "pricing_quantity": "80"},
    ]

    result = allocate_effective_cost("120.00", usage)

    assert result[0]["EffectiveCost"] == Decimal("40.00")
    assert result[1]["EffectiveCost"] == Decimal("80.00")

    total = sum(row["EffectiveCost"] for row in result)
    assert total == Decimal("120.00")


def test_rounding_reconciliation():
    usage = [
        {"charge_id": "U1", "pricing_quantity": "1"},
        {"charge_id": "U2", "pricing_quantity": "1"},
        {"charge_id": "U3", "pricing_quantity": "1"},
    ]

    result = allocate_effective_cost("100.00", usage)

    total = sum(row["EffectiveCost"] for row in result)

    assert total == Decimal("100.00")


def test_negative_purchase_cost_rejected():
    usage = [{"charge_id": "U1", "pricing_quantity": "1"}]

    with pytest.raises(ValueError):
        allocate_effective_cost("-10.00", usage)


def test_zero_quantity_rejected():
    usage = [{"charge_id": "U1", "pricing_quantity": "0"}]

    with pytest.raises(ValueError):
        allocate_effective_cost("10.00", usage)


def test_empty_usage_rejected():
    with pytest.raises(ValueError):
        allocate_effective_cost("10.00", [])