from collections import Counter

CHOICES = ("PASS", "HOLD", "CHALLENGE")


def tally(votes: dict[str, str], lead_id: str) -> str:
    """Return the majority choice. The Lead's vote breaks a tie."""
    # If nobody voted in time, the payment goes through
    if not votes:
        return "PASS"

    counts = Counter(votes.values())
    best = max(counts.values())
    winners = [choice for choice, count in counts.items() if count == best]
    if len(winners) == 1:
        return winners[0]
    return votes.get(lead_id, "PASS")