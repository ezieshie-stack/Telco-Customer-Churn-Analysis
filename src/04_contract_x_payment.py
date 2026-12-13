import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "db" / "churn.db"

q = """
SELECT
  contract,
  paymentmethod AS payment_method,
  COUNT(*) AS customers,
  ROUND(SUM(CASE WHEN churn='Yes' THEN 1 ELSE 0 END) * 1.0 / COUNT(*), 3) AS churn_rate
FROM customers
GROUP BY contract, paymentmethod
HAVING COUNT(*) >= 100
ORDER BY churn_rate DESC;
"""

with sqlite3.connect(DB) as conn:
    df = pd.read_sql_query(q, conn)

print(df.to_string(index=False))