import sqlite3
import pandas as pd
from pathlib import Path

# Define Database Path
BASE = Path(__file__).resolve().parents[1]
DB = BASE / "db" / "churn.db"

query = """
SELECT
  CASE
    WHEN monthlycharges < 30 THEN '$0 - $30'
    WHEN monthlycharges < 60 THEN '$30 - $60'
    WHEN monthlycharges < 90 THEN '$60 - $90'
    ELSE '$90+'
  END AS price_range,
  COUNT(*) AS customers,
  ROUND(
    SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) * 1.0 / COUNT(*),
    3
  ) AS churn_rate
FROM customers
GROUP BY price_range
ORDER BY price_range;
"""

def run():
    print("--- 08. Pricing Sensitivity Analysis ---")
    with sqlite3.connect(DB) as conn:
        df = pd.read_sql_query(query, conn)
    
    print(df.to_string(index=False))
    print("\n")

if __name__ == "__main__":
    run()
