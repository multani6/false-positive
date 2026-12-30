from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).resolve().parent.parent / "ml" / "model.joblib"
saved = joblib.load(MODEL_PATH)
MODEL = saved["model"]
FEATURES = saved["features"]

LABELS = {
    "amount_ratio": lambda v: f"Amount is {v}x the usual",
    "new_device": lambda v: "New device" if v else "Known device",
    "distance_km": lambda v: f"{v} km from usual location",
    "account_age_days": lambda v: f"Account is {v} days old",
    "failed_logins": lambda v: f"{v} failed logins",
    "txns_last_hour": lambda v: f"{v} payment(s) in the last hour",
    "new_beneficiary": lambda v: "New payee" if v else "Payee paid before",
}


def assess(values: dict):
    row = [[values[name] for name in FEATURES]]
    score = round(MODEL.predict_proba(row)[0][1] * 100)
    level = "High" if score >= 70 else "Medium" if score >= 40 else "Low"

    # Contribution of each feature = scaled value x model weight
    scaled = MODEL[0].transform(row)[0]
    impact = scaled * MODEL[1].coef_[0]
    top = sorted(zip(FEATURES, impact), key=lambda item: abs(item[1]), reverse=True)[:3]

    reasons = [
        f"{LABELS[name](values[name])} ({'raises' if weight > 0 else 'lowers'} risk)"
        for name, weight in top
    ]
    return [f"Risk score: {score}/100 ({level})"], reasons