
"""Synthetic FOCUS 1.2 EffectiveCost demonstration.

This is an isolated educational example. It does not modify the original
billing dataset or the confirmed-only production pipeline.
"""

from decimal import Decimal, ROUND_HALF_UP


def allocate_effective_cost(purchase_cost, usage_rows):
    """Allocate a synthetic commitment purchase across eligible usage rows.

    Allocation is proportional to PricingQuantity.
    """
    purchase_cost = Decimal(str(purchase_cost))
    total_quantity = sum(
        (Decimal(str(row["pricing_quantity"])) for row in usage_rows),
        Decimal("0"),
    )

    if purchase_cost < 0:
        raise ValueError("Purchase cost cannot be negative.")

    if total_quantity <= 0:
        raise ValueError("Total pricing quantity must be positive.")

    results = []
    allocated = Decimal("0")

    for index, row in enumerate(usage_rows):
        quantity = Decimal(str(row["pricing_quantity"]))

        if quantity <= 0:
            raise ValueError("Every usage quantity must be positive.")

        if index == len(usage_rows) - 1:
            # Assign rounding remainder to the final row.
            effective_cost = purchase_cost - allocated
        else:
            effective_cost = (
                purchase_cost * quantity / total_quantity
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            allocated += effective_cost

        results.append({
            **row,
            "EffectiveCost": effective_cost,
        })

    return results


if __name__ == "__main__":
    purchase_billed_cost = Decimal("120.00")

    usage = [
        {"charge_id": "USAGE-001", "pricing_quantity": "40"},
        {"charge_id": "USAGE-002", "pricing_quantity": "80"},
    ]

    purchase_effective_cost = Decimal("0.00")
    allocated_usage = allocate_effective_cost(
        purchase_billed_cost, usage
    )

    print("Purchase EffectiveCost:", purchase_effective_cost)

    for row in allocated_usage:
        print(row["charge_id"], row["EffectiveCost"])

    total = sum(
        (row["EffectiveCost"] for row in allocated_usage),
        Decimal("0"),
    )

    print("Purchase BilledCost:", purchase_billed_cost)
    print("Allocated EffectiveCost:", total)
    print("Reconciliation:", total == purchase_billed_cost)
