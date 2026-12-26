import sqlite3

DB_NAME = "krikbuzz.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'fan'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_a TEXT NOT NULL,
            team_b TEXT NOT NULL,
            venue TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'upcoming',
            runs INTEGER NOT NULL DEFAULT 0,
            wickets INTEGER NOT NULL DEFAULT 0,
            balls INTEGER NOT NULL DEFAULT 0,
            winner_team TEXT
        )
    """)

    columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(matches)"
        ).fetchall()
    ]

    if "winner_team" not in columns:
        conn.execute(
            "ALTER TABLE matches ADD COLUMN winner_team TEXT"
        )

    if "innings" not in columns:
        conn.execute(
            "ALTER TABLE matches ADD COLUMN innings INTEGER DEFAULT 1"
        )

    if "first_innings_runs" not in columns:
        conn.execute(
            "ALTER TABLE matches ADD COLUMN first_innings_runs INTEGER DEFAULT 0"
        )

    if "first_innings_balls" not in columns:
        conn.execute(
            "ALTER TABLE matches ADD COLUMN first_innings_balls INTEGER DEFAULT 0"
        )

    conn.execute("""
        CREATE TABLE IF NOT EXISTS balls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER NOT NULL,
            ball_number INTEGER NOT NULL,
            runs INTEGER NOT NULL DEFAULT 0,
            wicket INTEGER NOT NULL DEFAULT 0,
            commentary TEXT,
            FOREIGN KEY (match_id) REFERENCES matches(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            match_id INTEGER NOT NULL,
            predicted_team TEXT NOT NULL,
            points INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (match_id) REFERENCES matches(id),
            UNIQUE(user_id, match_id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            match_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (match_id) REFERENCES matches(id)
        )
    """)

    
        # Create demo matches only if the table is empty
    count = conn.execute(
        "SELECT COUNT(*) FROM matches"
    ).fetchone()[0]

    if count == 0:
        conn.executemany("""
            INSERT INTO matches (team_a, team_b, venue, status)
            VALUES (?, ?, ?, ?)
        """, [
            ("India", "Australia", "Mumbai", "live"),
            ("CSK", "MI", "Chennai", "upcoming"),
            ("RCB", "KKR", "Bengaluru", "upcoming")
        ])

    conn.commit()
    conn.close()