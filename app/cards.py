# Sample cards only. Scores and reasons come from the ML model.
from app.risk import assess
from app.case_files import add_story


CARDS = [
    {
        "title": "TXN-1042 | Rs 48,500",
        "behaviour": ["Usual amount: Rs 2,000 to 5,000", "Unusual spending frequency"],
        "identity": ["New device", "Unusual location", "Account age: 3 years"],
        "features": {
            "amount_ratio": 13.9,
            "new_device": 1,
            "distance_km": 1400,
            "account_age_days": 1095,
            "failed_logins": 0,
            "txns_last_hour": 6,
            "new_beneficiary": 0,
        },
        "payee": ["Payee: travel booking company"],
        "is_fraud": False,
        "story": "The customer was really travelling and booked a trip.",
        "extra": {
            "behaviour": ["Searched flights twice this week"],
            "identity": ["Password unchanged, OTP verified on the old number"],
            "reasons": ["Model has not seen travel history"],
            "payee": ["Payee is a verified merchant since 6 years"],
        },
    },
    {
        "title": "TXN-2087 | Rs 9,999",
        "behaviour": ["Usual amount: Rs 8,000 to 12,000", "Normal spending frequency"],
        "identity": ["Known device", "Usual location", "Account age: 5 years"],
        "features": {
            "amount_ratio": 1.0,
            "new_device": 0,
            "distance_km": 3,
            "account_age_days": 1825,
            "failed_logins": 0,
            "txns_last_hour": 1,
            "new_beneficiary": 1,
        },
        "payee": ["Payee: added 4 minutes ago, reported by other users"],
        "is_fraud": True,
        "story": "A caller tricked the customer into paying a scammer.",
        "extra": {
            "behaviour": ["Payment made during a 25 minute phone call"],
            "identity": ["Screen sharing app was active"],
            "reasons": ["Model has not seen call activity"],
            "payee": ["3 complaints against this payee today"],
        },
    },
    {
        "title": "TXN-3310 | Rs 1,850",
        "behaviour": ["Usual amount: Rs 1,000 to 3,000", "Normal spending frequency"],
        "identity": ["Known device", "Usual location", "Account age: 2 years"],
        "features": {
            "amount_ratio": 0.9,
            "new_device": 0,
            "distance_km": 2,
            "account_age_days": 730,
            "failed_logins": 0,
            "txns_last_hour": 1,
            "new_beneficiary": 0,
        },
        "payee": ["Payee: local grocery store"],
        "is_fraud": False,
        "story": "A regular monthly grocery payment.",
        "extra": {
            "behaviour": ["Same shop paid every month"],
            "identity": ["Fingerprint login used"],
            "reasons": ["Model found nothing unusual"],
            "payee": ["Payee is a verified local store"],
        },
    },
]

# Fill score and reasons for every card using the model
for card in CARDS:
    card["score"], card["reasons"] = assess(card["features"])

PANELS = {
    "Behaviour + Risk Analyst": ["behaviour", "score"],
    "Identity + Risk Analyst": ["identity", "reasons", "payee"],
    "Behaviour Analyst": ["behaviour"],
    "Identity Analyst": ["identity"],
    "Risk Analyst": ["score", "reasons"],
    "Investigation Manager": ["payee"],
}


def view_for(card: dict, role: str, player_count: int, held: bool = False):
    title, intro, card = add_story(card)
    sections = list(PANELS[role])

    # With 3 players there is no manager, so payee info goes to Behaviour
    if player_count == 3 and role == "Behaviour Analyst":
        sections.append("payee")

    lines = []
    for section in sections:
        lines.extend(card[section])

    # HOLD opens new evidence for every role
    if held:
        for section in sections:
            lines.extend(f"NEW: {clue}" for clue in card["extra"].get(section, []))

    return {"title": title, "intro": intro, "lines": lines}