# False Positive

### The money is about to leave. You have 60 seconds. Is it fraud?

A man steps off a crowded bus, and his wallet starts paying someone.
An SMS says the power will be cut tonight, and minutes later a payment is on its way.
A customer says she is home. Her card is busy shopping in another city.

Some of these are scams. Some are ordinary people having an ordinary day.
Block the wrong one and you punish an innocent customer. That is the **false positive**.

**[Open your first case](https://false-positive-oges.onrender.com)** (play with 2 to 4 people)

## How it works
Each player holds different clues, so you have to talk, argue and then vote in private: **PASS**, **HOLD** or **CHALLENGE**. An ML model gives a risk score with reasons, but the team decides.

Tournament mode puts many teams on the same 10 cases, with a live leaderboard for the organizer.

## Choices I made
- **Split clues:** nobody sees the whole picture, so the team has to talk.
- **Private voting:** nobody just copies the loudest person. A tie goes to a lead who rotates each round.
- **ML advises, humans decide:** the model helps, but never gives the final answer.
- **Mistakes cost both ways:** passing fraud hurts, and so does challenging a genuine customer.
- **Same cases for every team:** this keeps the tournament leaderboard fair.
- **Plain browser frontend:** players only open a link on their phone, with nothing to install.

## What is this?
A browser game for colleagues. Your team is a fraud desk: a payment comes in, and you decide if it is genuine or a scam. There are 10 cases in a match.

## How to play (team of 2 to 4)
1. Open the live link on your phone, enter your name and tap **Create Room**.
2. Share the room code. Teammates enter their name and the code, then tap **Join Room**.
3. The host taps **Start Game**. Everyone gets a role and their own clues.
4. You have 60 seconds. Discuss, use team chat, and pin important clues (2 pins each per round).
5. Vote **PASS**, **HOLD** or **CHALLENGE**. The majority wins.
6. **HOLD** gives 30 more seconds and a new clue. You get 3 per match, at most 1 per case.

## How to run a tournament
1. The organizer taps **Create Tournament** and shares the tournament code.
2. One person per team enters their name, the tournament code and a team name, then taps **Create Team Room**.
3. Teammates join with that team's room code (at least 2 players per team).
4. The organizer taps **Start All Teams** and watches the live leaderboard.

## Tech stack
Python, FastAPI, WebSockets, scikit-learn, SQLAlchemy, SQLite, HTML, CSS, JavaScript

## Run locally
```
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000

*The live demo runs on a free server, so the first load can take about a minute, and match history resets on restart.*