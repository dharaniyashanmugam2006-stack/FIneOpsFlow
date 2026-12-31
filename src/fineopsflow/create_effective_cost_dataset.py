import csv
from pathlib import Path
from decimal import Decimal

from fineopsflow.effective_cost_demo import allocate_effective_cost


def main():
    purchase_billed_cost = Decimal("120.00")

    usage_rows = [
        {
            "charge_id": "USAGE-001",
            "charge_category": "Usage",
            "pricing_quantity": "40",
            "pricing_unit": "Hours",
        },
        {
            "charge_id": "USAGE-002",
            "charge_category": "Usage",
            "pricing_quantity": "80",
            "pricing_unit": "Hours",
        },
    ]

    allocated_rows = allocate_effective_cost(
        purchase_billed_cost,
        usage_rows,
    )

    rows = [
        {
            "charge_id": "PURCHASE-001",
            "charge_category": "Purchase",
            "pricing_quantity": "1",
            "pricing_unit": "Commitment",
            "BilledCost": "120.00",
            "EffectiveCost": "0.00",
            "data_type": "SYNTHETIC_DEMO",
        }
    ]

    for row in allocated_rows:
        rows.append({
            "charge_id": row["charge_id"],
            "charge_category": row["charge_category"],
            "pricing_quantity": row["pricing_quantity"],
            "pricing_unit": row["pricing_unit"],
            "BilledCost": "0.00",
            "EffectiveCost": str(row["EffectiveCost"]),
            "data_type": "SYNTHETIC_DEMO",
        })

    output_path = Path("data/synthetic/effective_cost_demo.csv")

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Dataset created: {output_path}")
    print(f"Total rows: {len(rows)}")


if __name__ == "__main__":
    main()