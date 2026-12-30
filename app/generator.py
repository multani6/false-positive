import random

from app.risk import assess

DECK_SIZE = 10

# Each scenario: story, amount, amount_ratio, new_device, distance_km,
# account_age_days, failed_logins, txns_last_hour, new_beneficiary,
# payee, behaviour clue, identity clue, payee clue

# Genuine and looks normal
NORMAL = [
    ("A regular monthly grocery payment.", (800, 3000), (0.8, 1.2), 0, (0, 8), (500, 1500), 0, (1, 1), 0,
     "local grocery store", "Same shop paid every month", "Fingerprint login used", "Verified local store"),
    ("The customer paid the monthly electricity bill.", (900, 4000), (0.9, 1.3), 0, (0, 5), (600, 1500), 0, (1, 2), 0,
     "electricity board", "Paid around the same date each month", "Same phone used for 2 years", "Official government biller"),
    ("The customer sent the usual rent to the landlord.", (8000, 15000), (1.0, 1.1), 0, (0, 10), (700, 1500), 0, (1, 1), 0,
     "individual, saved contact", "Same amount sent for 11 months", "PIN entered correctly first time", "No complaints on record"),
    ("The customer paid a school fee instalment.", (12000, 30000), (1.1, 1.5), 0, (0, 15), (800, 1500), 0, (1, 1), 0,
     "school fee account", "A similar payment was made last term", "OTP verified on the old number", "Registered school account"),
]

# Fraud and looks risky
OBVIOUS = [
    ("The account was taken over after the password was stolen.", (30000, 90000), (7.0, 12.0), 1, (700, 2000), (60, 400), 4, (5, 8), 1,
     "unknown individual", "Several payments tried within minutes", "Password reset an hour ago", "Payee account opened this week"),
    ("A stolen phone was used to empty the wallet.", (15000, 40000), (6.0, 10.0), 1, (100, 500), (100, 700), 3, (6, 9), 1,
     "prepaid wallet", "Balance was drained in small steps", "SIM was moved to another handset", "Wallet linked to other complaints"),
    ("A cloned card was used from another city.", (20000, 60000), (5.0, 9.0), 1, (900, 1800), (200, 900), 2, (4, 7), 1,
     "electronics reseller", "A tiny test payment was made first", "Customer's own phone is still at home", "Merchant registered last month"),
    ("A phishing link captured the login details.", (25000, 70000), (6.0, 11.0), 1, (500, 1500), (30, 300), 4, (3, 6), 1,
     "unknown company", "Customer has never paid this category", "Login came through an unknown browser", "Payee name does not match the account"),
]

# Genuine but looks risky
UNUSUAL = [
    ("The customer was really travelling and booked a trip.", (35000, 60000), (9.0, 14.0), 1, (900, 1800), (900, 1400), 0, (4, 6), 0,
     "travel booking company", "Searched flights twice this week", "OTP verified on the old number", "Verified merchant since 6 years"),
    ("A family medical emergency needed an urgent payment.", (50000, 90000), (8.0, 12.0), 1, (200, 800), (700, 1500), 1, (2, 4), 1,
     "hospital billing account", "Fixed deposit was broken to arrange money", "Face verification passed", "Registered hospital"),
    ("The customer bought a new phone and shopped for a wedding.", (40000, 80000), (6.0, 10.0), 1, (0, 20), (600, 1500), 2, (4, 7), 0,
     "jewellery showroom", "Wedding hall was paid last month", "New phone was verified with the old one", "Well known showroom"),
]

# Fraud but looks normal
STEALTH = [
    ("A caller tricked the customer into paying a scammer.", (8000, 12000), (0.9, 1.1), 0, (0, 8), (1200, 1800), 0, (1, 1), 1,
     "individual added 4 minutes ago", "Payment made during a 25 minute phone call", "Screen sharing app was active", "3 complaints against this payee today"),
    ("A fake customer care agent asked for a refund fee.", (1500, 5000), (0.8, 1.2), 0, (0, 5), (700, 1500), 0, (1, 2), 1,
     "support services", "Customer searched a helpline number online", "A remote access app was installed today", "Name copies a real company"),
    ("A shop QR code was replaced with a scammer's code.", (500, 2500), (0.8, 1.3), 0, (0, 3), (500, 1500), 0, (1, 2), 1,
     "individual, not a shop", "Customer was standing at a usual shop", "Payment made by scanning a QR code", "Shop says no money was received"),
]

# Add-only extra scenarios (keeps existing lists and build_deck() untouched)
EXTRA_NORMAL = [
    ("Auto-debit for a yearly cloud storage renewal.", (1200, 3500), (0.9, 1.3), 0, (0, 6), (900, 1800), 0, (1, 1), 0,
     "cloud billing desk", "Same annual renewal as last year", "Saved card token verified", "Verified subscription merchant"),
]

EXTRA_OBVIOUS = [
    ("Late-night Rs 1.8L UPI transfer right after a SIM swap.", (140000, 195000), (11.0, 16.0), 1, (800, 2200), (45, 250), 5, (6, 10), 1,
     "fresh mule UPI ID", "Burst of failed checks before transfer", "Carrier SIM change SMS alert", "UPI handle flagged in 4 disputes"),
    ("Coordinated refund-ring payout during a flash sale.", (25000, 75000), (6.0, 11.0), 1, (300, 1200), (15, 180), 3, (5, 9), 1,
     "multiple order IDs in 3 minutes", "Repeat chargeback pattern on IP", "Device fingerprint rotated twice", "Merchant dispute ratio spiked"),
]

EXTRA_UNUSUAL = [
    ("Salary-day NEFT from an old dormant account for a wedding hall.", (85000, 160000), (10.0, 15.0), 1, (150, 600), (1100, 2000), 1, (2, 4), 1,
     "banquet hall escrow", "Account was quiet until salary credit", "Video KYC + branch callback passed", "Registered venue with GST"),
]

EXTRA_STEALTH = [
    ("Fake KYC link tricked the user into approving a collect request.", (9000, 24000), (1.0, 1.4), 0, (0, 12), (600, 1400), 0, (1, 2), 1,
     "merchant collect handle", "Approved within 12 seconds of SMS", "Overlay permission enabled today", "Multiple users reported KYC scam"),
]


def make_card(number, scenario, is_fraud):
    (story, amounts, ratios, new_device, distances, ages, failed, txns,
     new_payee, payee, behaviour_clue, identity_clue, payee_clue) = scenario

    amount = random.randint(*amounts)
    features = {
        "amount_ratio": round(random.uniform(*ratios), 1),
        "new_device": new_device,
        "distance_km": random.randint(*distances),
        "account_age_days": random.randint(*ages),
        "failed_logins": failed,
        "txns_last_hour": random.randint(*txns),
        "new_beneficiary": new_payee,
    }
    usual = round(amount / features["amount_ratio"], -2) or 500
    score, reasons = assess(features)

    return {
        "title": f"TXN-{number} | Rs {amount:,}",
        "behaviour": [
            f"Usual amount: around Rs {int(usual):,}",
            f"Payments in the last hour: {features['txns_last_hour']}",
        ],
        "identity": [
            "New device" if new_device else "Known device",
            f"Distance from usual location: {features['distance_km']} km",
            f"Account age: {features['account_age_days']} days",
            f"Failed logins today: {failed}",
        ],
        "score": score,
        "reasons": reasons,
        "payee": [f"Payee: {payee}", "New payee" if new_payee else "Paid before"],
        "is_fraud": is_fraud,
        "story": story,
        "extra": {
            "behaviour": [behaviour_clue],
            "identity": [identity_clue],
            "reasons": ["Model only sees the numbers, not the full story"],
            "payee": [payee_clue],
        },
    }


def build_deck():
    picks = (
        [(s, False) for s in random.sample(NORMAL, 3)]
        + [(s, True) for s in random.sample(OBVIOUS, 3)]
        + [(s, False) for s in random.sample(UNUSUAL, 2)]
        + [(s, True) for s in random.sample(STEALTH, 2)]
    )
    random.shuffle(picks)
    numbers = random.sample(range(1000, 10000), DECK_SIZE)
    return [make_card(n, s, fraud) for n, (s, fraud) in zip(numbers, picks)]


def build_spicy_deck():
    """Optional mix that pulls from both base and extra scenarios without altering build_deck()."""
    normal_pool = NORMAL + EXTRA_NORMAL
    obvious_pool = OBVIOUS + EXTRA_OBVIOUS
    unusual_pool = UNUSUAL + EXTRA_UNUSUAL
    stealth_pool = STEALTH + EXTRA_STEALTH

    picks = (
        [(s, False) for s in random.sample(normal_pool, 3)]
        + [(s, True) for s in random.sample(obvious_pool, 3)]
        + [(s, False) for s in random.sample(unusual_pool, 2)]
        + [(s, True) for s in random.sample(stealth_pool, 2)]
    )
    random.shuffle(picks)
    numbers = random.sample(range(1000, 10000), DECK_SIZE)
    return [make_card(n, s, fraud) for n, (s, fraud) in zip(numbers, picks)]
