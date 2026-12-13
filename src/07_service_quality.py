import sqlite3
import pandas as pd
from pathlib import Path

# Define Database Path
BASE = Path(__file__).resolve().parents[1]
DB = BASE / "db" / "churn.db"

query = """
SELECT
  internetservice,
  techsupport,
  COUNT(*) AS customers,
  ROUND(
    SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) * 1.0 / COUNT(*),
    3
  ) AS churn_rate
FROM customers
GROUP BY internetservice, techsupport
HAVING COUNT(*) >= 100
ORDER BY churn_rate DESC;
"""

def run():
    print("--- 07. Service Quality Analysis (Internet x Tech Support) ---")
    with sqlite3.connect(DB) as conn:
        df = pd.read_sql_query(query, conn)
    
    print(df.to_string(index=False))
    print("\n")

if __name__ == "__main__":
    run()
