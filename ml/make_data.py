import csv
import random
from pathlib import Path

random.seed(42)

ROWS = 5000
FRAUD_RATE = 0.3
OUT = Path(__file__).parent / "transactions.csv"


def chance(p):
    return 1 if random.random() < p else 0


def make_row():
    fraud = chance(FRAUD_RATE)
    # Some frauds look normal and some genuine payments look suspicious
    looks_fraud = 1 - fraud if chance(0.1) else fraud
    return {
        "amount_ratio": round(max(0.1, random.gauss(3.5 if looks_fraud else 1.3, 1.5)), 2),
        "new_device": chance(0.65 if looks_fraud else 0.12),
        "distance_km": round(random.expovariate(1 / (600 if looks_fraud else 80))),
        "account_age_days": random.randint(1, 500 if looks_fraud else 1500),
        "failed_logins": random.choices([0, 1, 2, 3, 4], weights=[35, 20, 20, 15, 10] if looks_fraud else [75, 17, 5, 2, 1])[0],
        "txns_last_hour": random.randint(1, 9 if looks_fraud else 4),
        "new_beneficiary": chance(0.7 if looks_fraud else 0.2),
        "is_fraud": fraud,
    }


rows = [make_row() for _ in range(ROWS)]
with open(OUT, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {ROWS} rows to {OUT}")