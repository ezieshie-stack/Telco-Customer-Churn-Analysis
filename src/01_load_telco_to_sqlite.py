import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]  # churn_project/
DATA = BASE / "data" / "telco_churn.csv"
DB   = BASE / "db" / "churn.db"

df = pd.read_csv(DATA)

# clean column names for SQL
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

with sqlite3.connect(DB) as conn:
    df.to_sql("customers", conn, if_exists="replace", index=False)

print("Loaded rows:", len(df))
print("Database path:", DB)