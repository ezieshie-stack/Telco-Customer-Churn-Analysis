import sqlite3
import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency

# Define Database Path
BASE = Path(__file__).resolve().parents[1]
DB = BASE / "db" / "churn.db"

def run():
    print("--- 09. Statistical Validation (Chi-Square) ---")
    
    with sqlite3.connect(DB) as conn:
        df = pd.read_sql_query("SELECT contract, churn FROM customers", conn)

    # contingency table
    contingency_table = pd.crosstab(df['contract'], df['churn'])
    print("Contingency Table (Contract vs Churn):")
    print(contingency_table)
    print("\n")

    # Chi-Square Test
    chi2, p, dof, expected = chi2_contingency(contingency_table)

    print(f"Chi-Square Statistic: {chi2:.2f}")
    print(f"P-Value: {p:.4e}")

    if p < 0.05:
        print(">> Result: Statistically Significant (Reject Null Hypothesis)")
        print("   Contract Type and Churn are dependent.")
    else:
        print(">> Result: Not Significant")
    print("\n")

if __name__ == "__main__":
    run()
