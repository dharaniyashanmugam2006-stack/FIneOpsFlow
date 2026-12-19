# Synthetic FOCUS 1.2 EffectiveCost Demonstration

## Purpose
This demonstration illustrates proportional allocation of a synthetic commitment purchase cost across eligible usage rows.

This is an isolated educational example. It does not modify the original cloud billing dataset or the confirmed-only production pipeline.

## Synthetic Dataset
File: `data/synthetic/effective_cost_demo.csv`

| Charge ID | Category | BilledCost | EffectiveCost |
|---|---|---:|---:|
| PURCHASE-001 | Purchase | 120.00 | 0.00 |
| USAGE-001 | Usage | 0.00 | 40.00 |
| USAGE-002 | Usage | 0.00 | 80.00 |

## Allocation Method
The synthetic purchase cost of 120.00 is allocated according to usage pricing quantities.

- USAGE-001 quantity: 40
- USAGE-002 quantity: 80
- Total quantity: 120

Allocation:
- USAGE-001: 120 x (40 / 120) = 40.00
- USAGE-002: 120 x (80 / 120) = 80.00

The purchase row has EffectiveCost of 0.00 in this fully utilized commitment example.

## Reconciliation
Total usage EffectiveCost = 40.00 + 80.00 = 120.00

Purchase BilledCost = 120.00

Reconciliation result: PASS

## Assumptions and Limitations
1. All data in this demonstration is synthetic.
2. The commitment is assumed to be fully utilized.
3. Allocation is proportional to PricingQuantity.
4. The final usage row receives any rounding remainder.
5. This is not a production-ready cloud-provider amortization engine.
6. Actual provider commitment identifiers, pricing time granularity, commitment status, and source amortization methodology are not modeled.
7. The original 54,750-row dataset and confirmed-only pipeline remain unchanged.

## Test Results
Five automated tests passed:
- Proportional allocation
- Rounding reconciliation
- Negative purchase cost rejection
- Zero quantity rejection
- Empty usage rejection

**Conclusion:** This demonstration validates the allocation logic for a controlled synthetic scenario. It does not establish that the original dataset's `amortized_cost` field is equivalent to FOCUS 1.2 `EffectiveCost`.
