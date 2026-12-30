import asyncio
import random
import secrets

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from app.cards import view_for
from app.history import init_db, list_recent_matches, save_match_history
from app import tournament as tm
from app.generator import DECK_SIZE, build_deck, build_spicy_deck
from app.scoring import score_round
from app.votes import CHOICES, tally

app = FastAPI()
init_db()

# All active rooms are kept in memory
rooms = {}

# Confusing characters (O, 0, I, 1) are left out
CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

ROUND_SECONDS = 60
REVEAL_SECONDS = 8
HOLD_SECONDS = 30
HOLD_TOKENS = 3
PINS_PER_ROUND = 2
CHAT_LIMIT = 30

ROLES = {
    2: ["Behaviour + Risk Analyst", "Identity + Risk Analyst"],
    3: ["Behaviour Analyst", "Identity Analyst", "Risk Analyst"],
    4: ["Behaviour Analyst", "Identity Analyst", "Risk Analyst", "Investigation Manager"],
}


def generate_room_code():
    while True:
        code = "".join(random.choices(CODE_CHARS, k=5))
        if code not in rooms:
            return code


def new_player(name: str):
    name = name.strip()[:20]
    if not name:
        raise HTTPException(status_code=400, detail="Name is required")
    return {"name": name, "token": secrets.token_urlsafe(16), "socket": None, "role": None}


def lead_player(room: dict):
    return room["players"][room["round"] % len(room["players"])]


def seconds_left(room: dict):
    if not room["started"] or room["decision"]:
        return 0
    return max(0, round(room["deadline"] - asyncio.get_running_loop().time()))


def pins_left(room: dict, player: dict):
    used = sum(1 for pin in room["pins"] if pin["token"] == player["token"])
    return PINS_PER_ROUND - used


async def broadcast_lobby(code: str):
    room = rooms[code]
    names = [player["name"] for player in room["players"]]
    card = room["deck"][room["round"]] if room["started"] else None

    # Each player gets a personal message
    for index, player in enumerate(room["players"]):
        if player["socket"] is None:
            continue
        message = {
            "type": "lobby",
            "players": names,
            "tournament": room["tournament"],
            "is_host": index == 0,
            "started": room["started"],
            "finished": room["finished"],
            "role": player["role"],
            "case": view_for(card, player["role"], len(names), room["held"]) if room["started"] else None,
            "lead": lead_player(room)["name"] if room["started"] else None,
            "round_number": room["round"] + 1,
            "total_rounds": DECK_SIZE,
            "seconds_left": seconds_left(room),
            "held": room["held"],
            "tokens": room["tokens"],
            "my_vote": room["votes"].get(player["token"]),
            "voted_count": len(room["votes"]),
            "decision": room["decision"],
            "score": room["score"],
            "health": room["health"],
            "result": room["result"],
            "chat": room["chat"],
            "pins": [{"name": pin["name"], "text": pin["text"]} for pin in room["pins"]],
            "pins_left": pins_left(room, player),
            "history": room["history"] if room["finished"] else [],
        }
        try:
            await player["socket"].send_json(message)
        except Exception:
            player["socket"] = None


async def collect_votes(code: str, seconds: int):
    room = rooms[code]
    room["votes"] = {}
    room["all_voted"] = asyncio.Event()
    room["deadline"] = asyncio.get_running_loop().time() + seconds
    await broadcast_lobby(code)

    # Voting ends when everyone has voted or the time is over
    try:
        await asyncio.wait_for(room["all_voted"].wait(), seconds)
    except asyncio.TimeoutError:
        pass

    return tally(room["votes"], lead_player(room)["token"])


def resolve_round(room: dict, decision: str):
    room["decision"] = decision
    card = room["deck"][room["round"]]
    is_fraud = card["is_fraud"]
    score, health = score_round(is_fraud, decision, room["held"])
    room["score"] += score
    room["health"] = max(0, room["health"] + health)
    room["result"] = {
        "truth": "FRAUD" if is_fraud else "GENUINE",
        "score_change": score,
        "health_change": health,
        "story": card["story"],
    }

    # Save the round for the final results screen
    model_score = int(card["score"][0].split()[2].split("/")[0])
    room["history"].append({
        "title": card["title"],
        "truth": room["result"]["truth"],
        "decision": decision,
        "model_score": model_score,
        "team_correct": (decision == "CHALLENGE") == is_fraud,
        "model_correct": (model_score >= 50) == is_fraud,
    })

    if room["tournament"]:
        tm.update_score(room["tournament"], room["code"], room["score"], len(room["history"]))


async def run_match(code: str):
    room = rooms[code]

    for index in range(len(room["deck"])):
        room["round"] = index
        room["decision"] = None
        room["result"] = None
        room["held"] = False
        room["pins"] = []

        decision = await collect_votes(code, ROUND_SECONDS)
        if decision == "HOLD":
            room["tokens"] -= 1
            room["held"] = True
            decision = await collect_votes(code, HOLD_SECONDS)

        resolve_round(room, decision)
        await broadcast_lobby(code)
        await asyncio.sleep(REVEAL_SECONDS)

        if room["health"] <= 0:
            break

    room["finished"] = True
    if not room.get("saved_to_db"):
        save_match_history(
            room_code=room["code"],
            score=room["score"],
            health=room["health"],
            tokens=room["tokens"],
            history=room["history"],
            tournament_code=room["tournament"],
        )
        room["saved_to_db"] = True
    await broadcast_lobby(code)


async def start_game(code: str, deck=None):
    room = rooms[code]
    count = len(room["players"])

    if room["started"] or count < 2:
        return

    # A fresh set of cards for every match
    room["deck"] = deck if deck is not None else build_spicy_deck()
    room["started"] = True
    for player, role in zip(room["players"], ROLES[count]):
        player["role"] = role

    room["deadline"] = asyncio.get_running_loop().time() + ROUND_SECONDS
    room["task"] = asyncio.create_task(run_match(code))


async def cast_vote(code: str, player: dict, choice: str):
    room = rooms[code]

    if not room["started"] or room["finished"] or room["decision"]:
        return
    if choice not in CHOICES or player["token"] in room["votes"]:
        return
    # HOLD needs a token and can be used only once per round
    if choice == "HOLD" and (room["held"] or room["tokens"] == 0):
        return

    room["votes"][player["token"]] = choice
    if len(room["votes"]) == len(room["players"]):
        room["all_voted"].set()

    await broadcast_lobby(code)


async def send_chat(code: str, player: dict, text):
    room = rooms[code]
    text = str(text or "").strip()[:150]

    if not room["started"] or not text:
        return

    room["chat"].append({"name": player["name"], "text": text})
    room["chat"] = room["chat"][-CHAT_LIMIT:]
    await broadcast_lobby(code)


async def pin_clue(code: str, player: dict, index, round_number):
    room = rooms[code]

    if not room["started"] or room["finished"] or room["decision"]:
        return
    # Ignore a late click that belongs to an earlier round
    if round_number != room["round"] + 1 or pins_left(room, player) <= 0:
        return

    # The server reads the clue itself, so a player cannot fake one
    card = room["deck"][room["round"]]
    lines = view_for(card, player["role"], len(room["players"]), room["held"])["lines"]
    if not isinstance(index, int) or not 0 <= index < len(lines):
        return

    pin = {"token": player["token"], "name": player["name"], "text": lines[index]}
    if pin not in room["pins"]:
        room["pins"].append(pin)
        await broadcast_lobby(code)


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/api/history")
def get_history(limit: int = 20):
    return {"matches": list_recent_matches(limit=limit)}


@app.post("/api/rooms")
def create_room(name: str):
    player = new_player(name)
    code = generate_room_code()
    rooms[code] = {
        "code": code,
        "tournament": None,
        "players": [player],
        "deck": [],
        "chat": [],
        "pins": [],
        "history": [],
        "started": False,
        "finished": False,
        "saved_to_db": False,
        "round": 0,
        "votes": {},
        "decision": None,
        "score": 0,
        "health": 100,
        "result": None,
        "deadline": 0,
        "held": False,
        "tokens": HOLD_TOKENS,
        "all_voted": None,
        "task": None,
    }
    return {"room_code": code, "token": player["token"]}


@app.post("/api/rooms/{code}/join")
async def join_room(code: str, name: str):
    code = code.upper()

    if code not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")

    room = rooms[code]
    if room["started"]:
        raise HTTPException(status_code=400, detail="Game already started")
    if len(room["players"]) >= 4:
        raise HTTPException(status_code=400, detail="Room is full")

    player = new_player(name)
    room["players"].append(player)
    await broadcast_lobby(code)
    return {"room_code": code, "token": player["token"]}


@app.post("/api/tournaments")
async def create_tournament():
    code, key = tm.create_tournament()
    return {"tournament_code": code, "organizer_key": key}


@app.post("/api/tournaments/{code}/rooms")
async def create_team_room(code: str, name: str, team_name: str):
    code = code.upper()
    created = create_room(name)
    room_code = created["room_code"]
    try:
        tm.add_team(code, room_code, team_name)
    except ValueError as error:
        del rooms[room_code]
        raise HTTPException(status_code=400, detail=str(error))
    rooms[room_code]["tournament"] = code
    return created


@app.post("/api/tournaments/{code}/start")
async def start_all(code: str, key: str):
    code = code.upper()
    teams = tm.tournaments.get(code, {}).get("teams", {})
    small = [t["name"] for r, t in teams.items() if len(rooms[r]["players"]) < 2]
    if small:
        raise HTTPException(status_code=400, detail="Need 2 players in: " + ", ".join(small))
    try:
        room_codes = tm.start_tournament(code, key, build_deck())
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    for room_code in room_codes:
        await start_game(room_code, tm.get_deck(code))
    return {"started_rooms": len(room_codes)}


@app.get("/api/tournaments/{code}")
async def tournament_status(code: str, key: str):
    code = code.upper()
    if code not in tm.tournaments:
        raise HTTPException(status_code=404, detail="Tournament not found")
    if key != tm.tournaments[code]["organizer_key"]:
        raise HTTPException(status_code=403, detail="Only the organizer can view this")
    return {
        "started": tm.tournaments[code]["started"],
        "leaderboard": tm.leaderboard(code),
    }


@app.websocket("/ws/{code}")
async def game_socket(websocket: WebSocket, code: str):
    code = code.upper()
    await websocket.accept()

    if code not in rooms:
        await websocket.close(code=1008)
        return

    player = None
    try:
        # The first message must contain the player's token
        auth = await websocket.receive_json()
        for candidate in rooms[code]["players"]:
            if candidate["token"] == auth.get("token"):
                player = candidate

        if player is None:
            await websocket.close(code=1008)
            return

        player["socket"] = websocket
        await broadcast_lobby(code)

        while True:
            data = await websocket.receive_json()
            is_host = player is rooms[code]["players"][0]
            if data.get("type") == "start" and is_host and not rooms[code]["tournament"]:
                await start_game(code)
            elif data.get("type") == "vote":
                await cast_vote(code, player, data.get("choice"))
            elif data.get("type") == "chat":
                await send_chat(code, player, data.get("text"))
            elif data.get("type") == "pin":
                await pin_clue(code, player, data.get("index"), data.get("round"))
    except WebSocketDisconnect:
        pass
    finally:
        if player is not None and player["socket"] is websocket:
            player["socket"] = None
