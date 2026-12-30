import csv
from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).parent
FEATURES = [
    "amount_ratio",
    "new_device",
    "distance_km",
    "account_age_days",
    "failed_logins",
    "txns_last_hour",
    "new_beneficiary",
]

with open(HERE / "transactions.csv", newline="") as f:
    rows = list(csv.DictReader(f))

X = [[float(row[name]) for name in FEATURES] for row in rows]
y = [int(row["is_fraud"]) for row in rows]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)

probs = model.predict_proba(X_test)[:, 1]
print(classification_report(y_test, model.predict(X_test)))
print("ROC AUC:", round(roc_auc_score(y_test, probs), 3))

joblib.dump({"model": model, "features": FEATURES}, HERE / "model.joblib")
print("Model saved to ml/model.joblib")