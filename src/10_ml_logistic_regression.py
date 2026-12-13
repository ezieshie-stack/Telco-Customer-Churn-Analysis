import sqlite3
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

# Define Database Path
BASE = Path(__file__).resolve().parents[1]
DB = BASE / "db" / "churn.db"

def run():
    print("--- 10. Predictive Modeling (Logistic Regression) ---")
    
    # 1. Load Data
    with sqlite3.connect(DB) as conn:
        df = pd.read_sql_query("SELECT * FROM customers", conn)

    # 2. Preprocessing
    # Drop ID and TotalCharges
    df = df.drop(['customerid', 'totalcharges'], axis=1)

    # Binary Churn
    df['churn'] = df['churn'].apply(lambda x: 1 if x == 'Yes' else 0)

    X = df.drop('churn', axis=1)
    y = df['churn']

    categorical_cols = X.select_dtypes(include=['object']).columns
    
    # Preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(drop='first'), categorical_cols)
        ],
        remainder='passthrough'
    )

    # Pipeline
    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', LogisticRegression(max_iter=1000))
    ])

    # 3. Train
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model.fit(X_train, y_train)

    # 4. Evaluate
    from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
    
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_prob)
    conf_matrix = confusion_matrix(y_test, y_pred)
    
    print(f"Model Accuracy: {acc:.2%}")
    print(f"ROC-AUC Score: {roc_auc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("\nConfusion Matrix:")
    print(conf_matrix)

    # 5. Coefficients
    feature_names = model.named_steps['preprocessor'].get_feature_names_out()
    coefficients = model.named_steps['classifier'].coef_[0]

    df_coef = pd.DataFrame({'feature': feature_names, 'coef': coefficients})
    df_coef['abs_coef'] = df_coef['coef'].abs()
    df_coef = df_coef.sort_values('abs_coef', ascending=False)

    print("\nTop 10 Churn Drivers (Coefficients):")
    print(df_coef[['feature', 'coef']].head(10).to_string(index=False))
    
    # Save metrics to reports/
    REPORT_DIR = BASE / "reports"
    REPORT_DIR.mkdir(exist_ok=True)
    with open(REPORT_DIR / "model_metrics.txt", "w") as f:
        f.write(f"Accuracy: {acc:.2%}\n")
        f.write(f"ROC-AUC: {roc_auc:.4f}\n\n")
        f.write("Classification Report:\n")
        f.write(classification_report(y_test, y_pred))
        f.write("\n\nConfusion Matrix:\n")
        f.write(str(conf_matrix))
    print(f"\nMetrics saved to {REPORT_DIR / 'model_metrics.txt'}")

if __name__ == "__main__":
    run()
