import os
import pandas as pd

path = r"C:\Users\Victus\Desktop\ai\dealership_data.csv"
print("File exists:", os.path.exists(path))
print("File size (bytes):", os.path.getsize(path))

with open(r"C:\Users\Victus\Desktop\ai\dealership_data.csv", "r", encoding="utf-8") as f:
    content = f.read()

print("Raw content:")
print(repr(content))


df = pd.read_csv(r"C:\Users\Victus\Desktop\ai\dealership_data.csv")
print(df)
