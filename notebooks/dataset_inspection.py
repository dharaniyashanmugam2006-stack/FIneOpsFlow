
import pandas as pd

files = {
    "Main Dataset": "data/raw/cloud_budget_2023_dataset.csv",
    "Daily Summary": "data/raw/cloud_budget_2023_dataset_daily_account_summary.csv",
    "Monthly Summary": "data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv"
}

for name, path in files.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    df = pd.read_csv(path)

    print("\nDataset Shape:")
    print(df.shape)

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 5 Records:")
    print(df.head())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    print("\nBasic Statistics:")
    print(df.describe(include="all"))

# Additional analysis of Main Dataset

df = pd.read_csv("data/raw/cloud_budget_2023_dataset.csv")

print("\nDATE RANGE:")
print(df["date"].min(), "to", df["date"].max())

print("\nCLOUD PROVIDERS:")
print(df["cloud_provider"].value_counts())

print("\nANOMALY COUNTS:")
print(df["is_anomaly"].value_counts())

print("\nBUDGET STATUS:")
print(df["budget_status"].value_counts())

print("\nCURRENCY:")
print(df["currency"].value_counts())


# Cost Analysis

df = pd.read_csv("data/raw/cloud_budget_2023_dataset.csv")

cost_columns = [
    "list_cost",
    "net_cost",
    "on_demand_cost",
    "amortized_cost",
    "discount_amount",
    "budget_amount"
]

print("\nCOST COLUMN SUMMARY:")
print(df[cost_columns].describe())

print("\nNEGATIVE COST VALUES:")
print((df[cost_columns] < 0).sum())

print("\nTOTAL NET COST:")
print(df["net_cost"].sum())

print("\nTOTAL LIST COST:")
print(df["list_cost"].sum())



# Cost Relationship Validation

df = pd.read_csv("data/raw/cloud_budget_2023_dataset.csv")

print("\nLIST COST - DISCOUNT AMOUNT vs NET COST:")

df["calculated_net_cost"] = (
    df["list_cost"] - df["discount_amount"]
)

df["net_cost_difference"] = (
    df["calculated_net_cost"] - df["net_cost"]
)

print("Matching records:")
print((df["net_cost_difference"].abs() < 0.01).sum())

print("Non-matching records:")
print((df["net_cost_difference"].abs() >= 0.01).sum())

print("\nBUDGET UTILIZATION CHECK:")

df["calculated_budget_pct"] = (
    df["net_cost"] / df["budget_amount"] * 100
)

print(df[[
    "net_cost",
    "budget_amount",
    "budget_utilization_pct",
    "calculated_budget_pct"
]].head(10))


# Investigate Budget Utilization Formula

df = pd.read_csv("data/raw/cloud_budget_2023_dataset.csv")

df["calculated_from_forecast"] = (
    df["forecast_monthly_cost"] / df["budget_amount"]
)

print("\nBUDGET UTILIZATION COMPARISON:")

print(df[[
    "forecast_monthly_cost",
    "budget_amount",
    "budget_utilization_pct",
    "calculated_from_forecast"
]].head(10))


# Validate Budget Utilization Formula

df = pd.read_csv("data/raw/cloud_budget_2023_dataset.csv")

df["calculated_budget_pct"] = (
    df["forecast_monthly_cost"] / df["budget_amount"]
)

df["difference"] = (
    df["budget_utilization_pct"] -
    df["calculated_budget_pct"]
)

print("\nBUDGET UTILIZATION VALIDATION:")

print("Matching records after rounding:")
print(
    (
        df["budget_utilization_pct"].round(4) ==
        df["calculated_budget_pct"].round(4)
    ).sum()
)

print("Non-matching records after rounding:")
print(
    (
        df["budget_utilization_pct"].round(4) !=
        df["calculated_budget_pct"].round(4)
    ).sum()
)

print("\nMaximum absolute difference:")
print(df["difference"].abs().max())