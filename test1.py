import pandas as pd
df = pd.read_csv(r"C:\Users\Victus\Desktop\ai\dealership_data.csv")
print(df)

print("missing values per column")
print(df.isnull().sum())

print("\nRows with missing data:")
print(df[df.isnull().any(axis=1)])
df= df.dropna(subset=["car_type"])
df["budget_lakhs"] = df["budget_lakhs"]= df["budget_lakhs"].fillna(df["budget_lakhs"].median())
df["family_size"]= df["family_size"].fillna(df["family_size"].median())

df= df.dropna(subset=["usage_type"])