import sqlite3
import time

# --------------------------
# DATABASE SETUP
# --------------------------
conn = sqlite3.connect("cyber_heist.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS missions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    answer TEXT,
    points INTEGER
)
""")

# Insert missions only once
cursor.execute("SELECT COUNT(*) FROM missions")
if cursor.fetchone()[0] == 0:
    missions_data = [
    ("Print Output",
     "Which keyword is used to display output in Python?",
     "print", 40),

    ("Variable Type",
     "What is the type of: x = 10 ? (int/str/list)",
     "int", 40),

    ("List Index",
     "What is the index of the first element in a list?",
     "0", 40),

    ("Loop Keyword",
     "Which keyword is used for looping? (for/if/repeat)",
     "for", 50),

    ("Function Keyword",
     "Which keyword is used to define a function?",
     "def", 50)
   ]
    cursor.executemany(
        "INSERT INTO missions (title, description, answer, points) VALUES (?, ?, ?, ?)",
        missions_data
    )
    # --------------------------
# HISTORY TABLE
# --------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_name TEXT,
    score INTEGER,
    time_taken INTEGER
)
""")

conn.commit()
# --------------------------
# TOP PLAYERS TABLE
# --------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS top_players (
    rank INTEGER,
    player_name TEXT,
    score INTEGER,
    time_taken INTEGER
)
""")

conn.commit()

# --------------------------
# START GAME
# --------------------------
print("💻 INITIALIZING Puzzel Arena ...")
time.sleep(1)

game_start = time.time()   

username = input("\nEnter your name: ")
cursor.execute("SELECT id FROM users WHERE username=?", (username,))
existing_user = cursor.fetchone()

if existing_user:
    user_id = existing_user[0]
else:
    cursor.execute(
        "INSERT INTO users (username) VALUES (?)",
        (username,)
    )
    conn.commit()
    user_id = cursor.lastrowid

score = 0

print(f"Welcome, {username} 😈")
time.sleep(1)

# --------------------------
# GAME LOOP
# --------------------------
cursor.execute("SELECT * FROM missions")
missions = cursor.fetchall()

for mission in missions:

    print("\n===================================")
    print(f"MISSION: {mission[1]}")
    print("===================================\n")
    print(mission[2])

    start_time = time.time()
    time_limit = 10

    user_input = input(f"\n> Enter command (within {time_limit}s): ").lower().strip()

    time_taken = time.time() - start_time   # ✅ single calculation

    if time_taken > time_limit:
        print("\n⏰ TIME UP!")
        print(f"✔ Correct answer: {mission[3]}")
        continue

    if user_input == mission[3]:
        time_taken = round(time_taken, 2)   # ✅ UPGRADE 1
        earned = mission[4] - int(time_taken)

        if earned < 10:
            earned = 10

        score += earned

        print("\n✅ ACCESS GRANTED")
        print(f"⚡ Points earned: {earned}")
        print(f"⏱ Time taken: {time_taken}s")

        # ✅ UPGRADE 2 (speed feedback)
        if time_taken < 3:
            print("🚀 Lightning fast!")
        elif time_taken < 6:
            print("⚡ Good speed!")
        else:
            print("🐢 Too slow!")

    else:
        print("\n❌ ACCESS DENIED")
        print(f"✔ Correct answer: {mission[3]}")

    input("\nPress Enter to continue...")

# --------------------------
# FINAL RESULTS
# --------------------------
total_time = int(time.time() - game_start)

# Save into history table
cursor.execute("""
INSERT INTO history (player_name, score, time_taken)
VALUES (?, ?, ?)
""", (username, score, total_time))

conn.commit()

print("\n🏆 FINAL SCORE:", score)
print(f"⏱ Total game time: {total_time} seconds")

# --------------------------
# TOP 5 LEADERBOARD
# --------------------------

print("\n🔥 TOP 5 HACKERS 🔥\n")

cursor.execute("""
SELECT player_name, score, time_taken
FROM history
ORDER BY score DESC, time_taken ASC
LIMIT 5
""")

top_players = cursor.fetchall()

rank = 1

for player in top_players:
    print(f"{rank}. 👤 {player[0]} | 🏆 {player[1]} pts | ⏱ {player[2]}s")
    rank += 1
# Clear old leaderboard
cursor.execute("DELETE FROM top_players")

# Get top 5 players from history
cursor.execute("""
SELECT player_name, score, time_taken
FROM history
ORDER BY score DESC, time_taken ASC
LIMIT 5
""")

leaders = cursor.fetchall()

rank = 1

for player in leaders:
    cursor.execute("""
    INSERT INTO top_players (rank, player_name, score, time_taken)
    VALUES (?, ?, ?, ?)
    """, (rank, player[0], player[1], player[2]))

    rank += 1

conn.commit()
conn.close()