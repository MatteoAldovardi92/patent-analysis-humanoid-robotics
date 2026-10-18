import json
import pandas as pd


"""
Rapid check on the quality of my data.
Here I checked for members of the same family, if there were missing abstracts or titles, 
found 100 different families (as expected). 
Three of the abstracts are empty and will be discarde
Titles won't be used because in a preliminary step provided to much noise
"""

# 1. Load data into DataFrame
with open("first_100_patents.json", "r", encoding="utf-8") as f:
    df = pd.DataFrame(json.load(f))

# 2. Check for missing or empty text
print("Missing or empty values:")
print(df[["abstract"]].isna().sum())
print("Empty string count:")
print((df["abstract"].str.strip() == "").sum())

# 3. Check for patent family duplicates
print("\nTotal patents:", len(df))
print("Unique families:", df["family_id"].nunique())

# 4. Inspect one raw abstract
print("\n--- Sample Abstract ---")
print(df["abstract"].iloc[0])