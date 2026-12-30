# False Positive

### The money is about to leave. You have 60 seconds. Is it fraud?

A man steps off a crowded bus, and his wallet starts paying someone.
An SMS says the power will be cut tonight, and minutes later a payment is on its way.
A customer says she is home. Her card is busy shopping in another city.

Some of these are scams. Some are ordinary people having an ordinary day.
Block the wrong one and you punish an innocent customer. That is the **false positive**.

**[Open your first case](https://false-positive-oges.onrender.com)** (grab 1 to 3 teammates)

## The twist
Nobody sees the whole picture. Each player holds different clues, so you have to talk, argue and then vote in private.

A machine learning model gives a risk score and its reasons. It can advise you, but **it does not decide. You do.**

## Your call
| Decision | What it means |
|---|---|
| **PASS** | You trust it. Let the money go. |
| **HOLD** | Not sure yet. Spend a token to buy more time and one more clue. |
| **CHALLENGE** | Something is wrong. Stop and verify. |

| Outcome | Score |
|---|---|
| Genuine payment passed | +100 |
| Genuine payment challenged | -100 |
| Fraud challenged | +150 |
| Fraud passed | -300 |
| Using HOLD | -25 extra |

## Play it with the whole office
Tournament mode puts many teams on the same 10 cases, with a live leaderboard for the organizer.

## Under the hood
Python, FastAPI, WebSockets, scikit-learn, SQLAlchemy, SQLite, HTML, CSS, JavaScript

## Run locally
```
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000

*The live demo runs on a free server, so the first load can take about a minute, and match history resets on restart.*