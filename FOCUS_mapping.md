 # 1.Review Findings Across All 40 Columns
- **Columns That Can Map Directly or Closely to FOCUS Fields:**
date (derives ChargePeriodStart and exclusive ChargePeriodEnd), cloud_provider (Provider), account_id (BillingAccountId), project_id (SubAccountId), region (RegionId / RegionName), service (ServiceName and ServiceCategory with value mapping), resource_type (ResourceType), usage_quantity (ConsumedQuantity), usage_unit (ConsumedUnit), list_cost (ListCost), amortized_cost (EffectiveCost), currency (BillingCurrency), and tags (Tags, tags need conversion from key-value strings into FOCUS-compatible JSON.).

- **Mappings Needing Further Validation:**

    - **Cost columns (amortized_cost, net_cost, on_demand_cost, list_cost):** 
FOCUS defines EffectiveCost (includes discounts and amortization of upfront/recurring commitments) and BilledCost (invoiced amount, inclusive of discounts/reduced rates, excluding amortization of upfront commitments). Verify whether amortized_cost matches FOCUS EffectiveCost and whether net_cost represents BilledCost or post-discount unamortized cost.

    - **Date & timestamp precision (date):** 
FOCUS ChargePeriodStart and ChargePeriodEnd are timestamps with an exclusive end boundary. Converting a daily date requires confirming timezone (UTC) and setting ChargePeriodEnd to date + 1 day at 00:00:00Z.

     - **Account hierarchy (account_id, project_id):** 
Confirm whether account_id is the billing/payer account (BillingAccountId) or a sub-account (SubAccountId), and how project_id maps to SubAccountId.

    - **Service & region semantics (service, region):** 
service must be mapped to FOCUS's controlled ServiceCategory values rather than copied raw, and region needs validation to see if it holds standardized region IDs (RegionId) or display names (RegionName).

   - **Savings & discounts (reserved_savings, savings_plan_savings, spot_savings, discount_amount):** 
FOCUS tracks commitment discounts via CommitmentDiscountId, CommitmentDiscountType, CommitmentDiscountCategory, and CommitmentDiscountStatus, plus ChargeCategory (cannot be reliably inferred from cost signs alone) rather than separate provider-specific savings columns.

### FOCUS Required Fields – Availability and Mapping Status

According to the FOCUS 1.2 specification, mandatory fields must be included in a compliant Cost and Usage dataset. The following classification identifies fields that have possible mappings and fields for which no direct source column is available in our dataset.

**1. Mandatory FOCUS fields with no direct source column identified:**

- BillingAccountName
- BillingPeriodStart
- BillingPeriodEnd
- ChargeCategory
- ChargeClass
- ChargeDescription
- ContractedCost
- InvoiceIssuer
- PricingQuantity
- PricingUnit
- Publisher

These fields do not have direct one-to-one source columns identified in the current dataset. They should not be populated with unsupported assumptions. Any derivation requires reliable source information or validated business rules.

**2. Mandatory FOCUS fields with possible mappings requiring validation:**

| FOCUS field | Possible dataset column | Validation required |
|---|---|---|
| BilledCost | net_cost | Confirm billing and amortization semantics. |
| BillingAccountId | account_id | Confirm billing account hierarchy. |
| BillingCurrency | currency | Validate ISO 4217 currency format. |
| ChargePeriodStart | date | Validate date granularity and timezone. |
| ChargePeriodEnd | date | Derive exclusive end timestamp after validating timezone and daily granularity. |
| EffectiveCost | amortized_cost | Confirm amortization and discount treatment. |
| ListCost | list_cost | Validate cost calculation semantics. |
| Provider | cloud_provider | Validate provider naming and format. |
| ServiceCategory | service | Map service values to FOCUS categories. |
| ServiceName | service | Validate service naming semantics. |

These are candidate mappings, not confirmed mappings. They require further validation before being used in the standardized FOCUS output.

**3. Conditional and recommended FOCUS fields:**

Other FOCUS fields have Conditional or Recommended feature levels. Examples include RegionId, RegionName, ResourceType, ConsumedQuantity, ConsumedUnit, Tags, and ServiceSubcategory. Their availability should be evaluated based on the source data and applicable FOCUS requirements.

The mapping table above documents the current candidate mappings and limitations. Fields without reliable source information should remain unavailable rather than being populated with invented values.

- **Non-FOCUS Analytical & Budget Fields:** Calendar helper columns (year, month, day, day_of_week, is_month_start, is_month_end), organizational dimensions (environment, business_unit, department, cost_center), budget/forecast/anomaly metrics (forecast_monthly_cost, budget_amount, budget_utilization_pct, budget_status, cost_variance_7d_pct, cost_variance_30d_pct, anomaly_score, is_anomaly), and coverage percentages (savings_plan_coverage_pct, reserved_instance_coverage_pct, discount_rate_pct) are not standard FOCUS columns; retain them in dbt/OLAP analytical tables or FOCUS extension (x_) columns rather than forcing them into core FOCUS fields.

# 2.FOCUS Mapping Table
| Original dataset column | Corresponding FOCUS column | Mapping status | Remarks |
|:---:|:---:|:---:| :---: |
| date |ChargePeriodStart / ChargePeriodEnd	|Tentative | Daily date can populate ChargePeriodStart (as UTC timestamp) and ChargePeriodEnd (date + 1 day exclusive); validate timezone and granularity. |
| year | None (Calendar attribute) | Unavailable	| No direct FOCUS field; derive in SQL/dbt or keep as an analytics helper column. |
| month	| None (Calendar attribute)	| Unavailable	|No direct FOCUS field; useful for BillingPeriodStart/BillingPeriodEnd derivation if monthly billing aligns with calendar month. |
| day	| None (Calendar attribute)	| Unavailable	| No direct FOCUS field; redundant once ChargePeriodStart is standardized.|
| day_of_week	| None (Calendar attribute)	| Unavailable	| No direct FOCUS field; keep in dbt/dashboard models if needed. |
| is_month_start	| None (Calendar flag)	| Unavailable	| No direct FOCUS field; analytics helper flag only. |
| is_month_end	| None (Calendar flag)	| Unavailable	| No direct FOCUS field; analytics helper flag only. |
| cloud_provider	| Provider | Tentative	| Maps to Provider once provider naming/casing is verified against FOCUS conventions.
| account_id	| BillingAccountId	| Tentative |	Likely BillingAccountId, but confirm whether account_id is the billing account or a sub-account in multi-account setups.|
| project_id	| SubAccountId	| Tentative	| Often corresponds to SubAccountId (e.g., project/subscription/child account); verify exact account hierarchy semantics. |
| environment	| None (Extension / Tag) |	Unavailable	| Not a core FOCUS column; retain as a dbt dimension or FOCUS extension (x_environment).|
| business_unit	| None (Allocation / Extension)	| Unavailable	| Not a core FOCUS column; use in dbt chargeback/allocation or as an extension (x_business_unit).|
| department |	None (Allocation / Extension) |	Unavailable |	Not a core FOCUS column; use in dbt allocation/chargeback or as an extension (x_department).|
| cost_center |	None (Allocation / Extension) |	Unavailable	| Not a core FOCUS column; use in dbt allocation/chargeback or as an extension (x_cost_center). |
| region	| RegionId / RegionName | Tentative	| Confirm whether values are provider region codes (RegionId) or display labels (RegionName). |
| service	| ServiceName (and ServiceCategory)	| Tentative	| Raw service label can map to ServiceName, while ServiceCategory requires controlled vocabulary mapping (Compute, Storage, etc.). |
| resource_type	| ResourceType | Tentative | Confirm whether values match FOCUS ResourceType expectations rather than broad service/SKU labels. |
| usage_quantity	| ConsumedQuantity	| Tentative	| Aligns conceptually with ConsumedQuantity, pending verification of units and non-usage rows. |
| usage_unit	| ConsumedUnit	| Tentative	| Maps to ConsumedUnit; validate unit strings and ensure no numeric multipliers are embedded. |
| list_cost |	ListCost	| Tentative	| Confirm that list_cost equals public list unit price times pricing quantity without discounts/amortization. |
| savings_plan_coverage_pct	| None (Derived metric) |	Unavailable	| Coverage percentage is a derived FinOps KPI, not a FOCUS raw charge column. |
| reserved_instance_coverage_pct	| None (Derived metric)	| Unavailable	| Coverage percentage is a derived FinOps KPI, not a FOCUS raw charge column. |
| discount_rate_pct	| None (Derived metric)	| Unavailable	| Percentage rate is not a standard FOCUS cost column; compute from cost/price fields if needed. |
| discount_amount | None (Derived / Credit context) | Unavailable | FOCUS represents cost differences through its cost and pricing fields. ChargeCategory classifies the nature of a charge; discount_amount should not automatically be mapped to Credit without supporting billing information. |
| net_cost	| BilledCost (or EffectiveCost) |	Tentative	| Do not force without checking whether net_cost excludes upfront amortization (BilledCost) or includes it (EffectiveCost). |
| on_demand_cost | None (Pricing/Rate context) | Unavailable | No direct FOCUS cost column for on-demand-only cost; evaluate via pricing/commitment fields or keep in analytics. |
| reserved_savings |		None (Analytics / Extension) | Unavailable |	FOCUS uses commitment columns (CommitmentDiscountId, CommitmentDiscountType, CommitmentDiscountCategory, CommitmentDiscountStatus) rather than separate savings dollar columns.|
|savings_plan_savings	 | None (Analytics / Extension)	| Unavailable	| Same as reserved_savings: map commitment discount metadata to FOCUS commitment columns and keep raw savings figures in analytics/extensions if needed. |
|spot_savings	| None (Pricing/Extension)	| Unavailable	| No direct FOCUS savings-amount column; spot pricing belongs in pricing/SKU/extension context rather than a core FOCUS cost field. |
| amortized_cost	| EffectiveCost	| Tentative	| Matches the concept of EffectiveCost (discounts + amortized commitment fees), pending confirmation of exact amortization rules. |
| forecast_monthly_cost	| None (Forecast metric)	| Unavailable	| Forecasts are planning figures, not FOCUS actual charges; keep in dbt/BI forecasting models. |
| budget_amount	| None (Budget metric)	| Unavailable	| Budget targets are outside FOCUS billing charge records; handle in dbt budget marts. |
| budget_utilization_pct	| None (Derived budget metric)	| Unavailable	| Derived ratio comparing spend to budget; keep in analytics/dashboard layer. |
| budget_status	| None (Derived budget status)	| Unavailable	| Derived threshold label (Under, Near, Over, etc.); keep in analytics/dashboard layer. |
| cost_variance_7d_pct |	None (Derived time-series metric)	| Unavailable	| 7-day variance is a time-series calculation in dbt/SQL, not a FOCUS column. |
| cost_variance_30d_pct |	None (Derived time-series metric)	| Unavailable	| 30-day variance is a time-series calculation in dbt/SQL, not a FOCUS column. |
| anomaly_score |	None (Derived anomaly metric)	| Unavailable	| Anomaly scoring belongs in analytics/monitoring pipelines, not raw FOCUS schema. |
| is_anomaly |	None (Derived anomaly flag)	| Unavailable	| Anomaly indicator flag belongs in analytics/monitoring pipelines, not raw FOCUS schema. |
| currency	| BillingCurrency	| Tentative	| Likely maps to BillingCurrency; confirm ISO 4217 currency code format (e.g., USD). |
| tags	| Tags / Extension	| Tentative	| Maps to tag representation if stored as structured key-value pairs; validate format (JSON/map/string) before normalizing. Tag keys and tag values are preserved after trimming surrounding whitespace. |
