# Telco Customer Churn: Who Leaves, Why, and What to Try First

An analysis of 7,043 telecom customers, of whom 1,869 (26.5%) left. Churn concentrates in three places: month-to-month
contracts, the first year of service, and fiber internet customers without tech support. A simple model flags
customers likely to leave, and a cost check shows why a blanket discount is the wrong fix.

![Churn rate by internet service and tech support](docs/internet_tech_support.png)

| Customers | Left | Highest-risk segment | Model (test set) |
|---|---|---|---|
| 7,043 | 1,869 (26.5%), paying $139K a month between them | Month-to-month and paying by electronic check: 53.7% churn | ROC-AUC 0.86; catches 58% of leavers |

## The problem

A telecom provider can see that customers are leaving but not who is likely to go next, why, or which fix is worth
paying for. The questions were: which customers churn most, is the pattern real or chance, can we flag at-risk
customers early, and does an obvious fix such as a discount actually pay for itself?

## What I did

1. **Loaded the data into SQLite** so each question could be answered with a SQL query
   ([src/01_load_telco_to_sqlite.py](src/01_load_telco_to_sqlite.py)).
2. **Broke churn down one driver at a time:** contract type, payment method, tenure, internet service with tech
   support, and monthly charges, then the combinations (contract with payment, tenure with contract).
3. **Tested whether the contract pattern is real** with a chi-square test of independence.
4. **Built a logistic regression model** (scikit-learn pipeline with one-hot encoding, 80/20 train/test split) to flag
   customers likely to leave, and read its coefficients to see which factors matter most.
5. **Checked a retention idea against its cost:** a 20% discount for all fiber customers.

The full walkthrough with charts is in [notebooks/01_analysis.ipynb](notebooks/01_analysis.ipynb).

## The result

| Finding | Evidence |
|---|---|
| Contract type is the biggest driver | Churn is 42.7% on month-to-month contracts, 11.3% on one-year and 2.8% on two-year (chi-square p < 10^-250) |
| The riskiest combination | Month-to-month plus electronic check: 1,850 customers, 53.7% churn |
| The first year is the danger zone | 47.4% churn in months 0 to 12 against 9.5% after four years; the first year holds 55.5% of all leavers |
| Fiber without tech support stands out | 49.4% churn, against 22.6% for fiber customers with tech support |
| Payment method matters | Electronic check 45.3% churn; automatic card or bank payments 15 to 17% |
| Price alone is not the story | Churn rises from 9.8% under $30 a month to about 33% above $60, then levels off |
| The model can rank customers by risk | Test set of 1,409 customers: ROC-AUC 0.86, accuracy 82%; of customers it flags, 69% do leave, and it catches 58% of all leavers |
| A blanket discount loses money | 20% off for all fiber customers, even if it cut their churn by 30%, brings in $4,440 a month less than doing nothing |

![Churn by tenure and contract](docs/tenure_contract.png)

Month-to-month customers stay risky at every tenure: about 55% churn in the first six months and still about 31%
after two years. One- and two-year customers stay low throughout.

**What I'd recommend testing**, each as a small pilot measured against a control group:

1. Offer month-to-month customers in their first year a one-year contract at a locked price.
2. Include tech support for new fiber customers, the segment where the gap between having it and not is widest.
3. Offer a small bill credit for moving from electronic check to automatic payment.

Not a blanket discount: the cost check above shows it gives away more revenue than it saves.

## Data

The public IBM "Telco Customer Churn" sample dataset: 7,043 customers, one row each, with services, contract,
billing, tenure and whether they left. It is a single snapshot, so it shows who left, not when, and it cannot
measure what a retention offer would really achieve. The discount check uses an assumed effect (30% less churn),
not a measured one.

## My role

Independent project. I did the analysis, the SQL and Python, the model and the recommendations.

## Technical detail

- **Python** 3.11: pandas, scikit-learn, SciPy, matplotlib and seaborn; **SQLite** for the queries
  ([requirements.txt](requirements.txt)).
- **Scripts:** [src/](src/) has one script per question, 01 (load) to 10 (model). Model results are in
  [reports/model_metrics.txt](reports/model_metrics.txt).
- **Model:** logistic regression, max_iter 1000, `random_state=42`. Customer ID and total charges are dropped (total
  charges is roughly tenure times monthly charge, so it repeats information the model already has). Strongest risk
  factors: fiber optic internet; strongest protective factors: two-year and one-year contracts.
- **Run it:** `pip install -r requirements.txt`, then `python src/01_load_telco_to_sqlite.py` and
  `python src/10_ml_logistic_regression.py`. Library versions are pinned in `requirements.txt`; the figures in
  `reports/model_metrics.txt` come from those versions.
