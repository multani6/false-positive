from app import tournament as tm

code, key = tm.create_tournament()
tm.add_team(code, "ROOM1", "Team A")
tm.add_team(code, "ROOM2", "Team B")
print(tm.start_tournament(code, key, [{"id": 1}]))
tm.update_score(code, "ROOM2", -300, 1)
tm.update_score(code, "ROOM1", 100, 1)
for row in tm.leaderboard(code):
    print(row)