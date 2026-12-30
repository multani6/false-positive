"""Story cases: the story first, then the clues, then the verdict."""

ROLES = ["behaviour", "identity", "network", "risk"]


def case(title, story, behaviour, identity, network, is_fraud, truth):
    return {"title": title, "story": story, "is_fraud": is_fraud, "truth": truth,
            "clues": {"behaviour": behaviour, "identity": identity, "network": network}}


CASES = [
    case("Midnight Wedding Gift",
         "2:10 AM. Rs 48,000 is leaving Mrs. Sharma's account for a new number. "
         "Her niece gets married tomorrow... or has someone got into her phone?",
         "She is usually asleep by 10 PM.",
         "The login came from a new phone, but from the same city.",
         "The receiving number belongs to a jeweller registered for six years.",
         False, "The gift was real. She bought jewellery for the bride."),
    case("The Helpful Caller",
         "A 'customer care officer' is on the line with Mr. Verma. "
         "He is sending Rs 9,999 to 'unblock' his card.",
         "He has never sent money during a phone call before.",
         "His own phone is being used, and a screen sharing app was just installed.",
         "The receiving account was opened four days ago.",
         True, "The caller was a scammer watching Mr. Verma's screen."),
    case("Digital Arrest",
         "Mrs. Iyer is moving Rs 2,00,000 from her savings. "
         "She has been on a video call for three hours and will not hang up.",
         "She broke a fixed deposit today, for the first time in years.",
         "Login is from her usual phone and home network.",
         "Several unrelated people sent large sums to this account this week.",
         True, "Fake officers told her she was under 'digital arrest'."),
    case("Hostel Fees",
         "11:45 PM. Mr. Khan is sending Rs 62,000 to an account he has never paid. "
         "His son says the hostel deadline is midnight.",
         "He pays school fees every July, and this is July.",
         "Login is from his usual phone.",
         "The account is a college collection account with hundreds of payers.",
         False, "The fees were real. The college had changed its bank."),
    case("The Missing Phone",
         "Rohit's account is sending Rs 15,000, five times in ten minutes. "
         "He boarded a crowded bus an hour ago.",
         "He normally makes one or two small payments a day.",
         "The PIN was reset minutes before the first payment.",
         "All five payments go to the same new wallet.",
         True, "The phone was stolen on the bus."),
]


def clues_for(case_data, player_roles, risk_score):
    """Return {role: [clues]}. Clues of missing roles are shared among players."""
    all_clues = dict(case_data["clues"], risk=f"Model score {risk_score}/100.")
    hands = {role: [all_clues[role]] for role in player_roles}
    spare = [role for role in ROLES if role not in player_roles]
    for i, role in enumerate(spare):
        hands[player_roles[i % len(player_roles)]].append(all_clues[role])
    return hands


def reveal(case_data, team_vote):
    """Build the verdict text for PASS, HOLD or CHALLENGE."""
    if case_data["is_fraud"]:
        ending = {"PASS": "You let the money go.",
                  "HOLD": "You froze the payment in time.",
                  "CHALLENGE": "Your verification check exposed it."}
    else:
        ending = {"PASS": "You trusted the customer, and you were right.",
                  "HOLD": "You stopped a genuine payment.",
                  "CHALLENGE": "A quick check cleared a genuine payment."}
    return f"{case_data['truth']} {ending[team_vote]}"