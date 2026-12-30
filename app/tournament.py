import copy
import secrets
import string

ALPHABET = string.ascii_uppercase + string.digits
tournaments = {}


def create_tournament():
    code = "".join(secrets.choice(ALPHABET) for _ in range(6))
    while code in tournaments:
        code = "".join(secrets.choice(ALPHABET) for _ in range(6))
    tournaments[code] = {
        "organizer_key": secrets.token_urlsafe(16),
        "started": False,
        "deck": [],
        "teams": {},
    }
    return code, tournaments[code]["organizer_key"]


def add_team(code, room_code, team_name):
    t = tournaments.get(code)
    if t is None:
        raise ValueError("Tournament not found")
    if t["started"]:
        raise ValueError("Tournament already started")
    name = team_name.strip()
    if not name:
        raise ValueError("Team name is required")
    if any(x["name"].lower() == name.lower() for x in t["teams"].values()):
        raise ValueError("Team name already taken")
    t["teams"][room_code] = {"name": name, "score": 0, "cards_done": 0}


def start_tournament(code, organizer_key, cards):
    t = tournaments.get(code)
    if t is None:
        raise ValueError("Tournament not found")
    if organizer_key != t["organizer_key"]:
        raise ValueError("Only the organizer can start")
    if t["started"]:
        raise ValueError("Tournament already started")
    if not t["teams"]:
        raise ValueError("No teams have joined")
    t["started"] = True
    t["deck"] = copy.deepcopy(cards)
    return list(t["teams"])


def get_deck(code):
    return copy.deepcopy(tournaments[code]["deck"])


def update_score(code, room_code, score, cards_done):
    team = tournaments[code]["teams"][room_code]
    team["score"] = score
    team["cards_done"] = cards_done


def leaderboard(code):
    teams = tournaments[code]["teams"].values()
    ranked = sorted(teams, key=lambda x: (-x["score"], -x["cards_done"], x["name"]))
    return [{"rank": i, **team} for i, team in enumerate(ranked, start=1)]