def score_round(is_fraud: bool, decision: str, used_hold: bool = False):
    """Return (score_change, health_change) for a final PASS or CHALLENGE."""
    if is_fraud:
        score, health = (150, 0) if decision == "CHALLENGE" else (-300, -25)
    else:
        score, health = (100, 0) if decision == "PASS" else (-100, -8)

    if used_hold:
        score -= 25
        if not is_fraud:
            health -= 2

    return score, health