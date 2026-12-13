import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "db" / "churn.db"

query = """
SELECT
  CASE
    WHEN tenure BETWEEN 0 AND 6 THEN '0-6 months'
    WHEN tenure BETWEEN 7 AND 12 THEN '7-12 months'
    WHEN tenure BETWEEN 13 AND 24 THEN '13-24 months'
    ELSE '25+ months'
  END AS tenure_band,
  contract,
  COUNT(*) AS customers,
  ROUND(
    SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) * 1.0 / COUNT(*),
    3
  ) AS churn_rate
FROM customers
GROUP BY tenure_band, contract
HAVING COUNT(*) >= 100
ORDER BY tenure_band, churn_rate DESC;
"""

with sqlite3.connect(DB) as conn:
    df = pd.read_sql_query(query, conn)

print(df.to_string(index=False))