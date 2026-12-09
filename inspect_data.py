import pandas as pd

path = r"data\raw\cloud_budget_2023_dataset.csv"

df = pd.read_csv(path)

print("Shape (rows, columns):", df.shape)
print("\nColumns and types:")
print(df.dtypes)
print("\nFirst 5 rows:")
print(df.head())
print("\nMissing values per column:")
print(df.isna().sum())
print("\nDuplicate rows:", df.duplicated().sum())