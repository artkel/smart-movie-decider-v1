import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "movies.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # User actions table: stores watched and favorite movie IDs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        movie_id INTEGER NOT NULL,
        action TEXT NOT NULL, -- 'watched' or 'favorite'
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(movie_id, action)
    )
    """)
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

def add_user_action(movie_id: int, action: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT OR IGNORE INTO user_actions (movie_id, action) VALUES (?, ?)", (movie_id, action))
        conn.commit()
    finally:
        conn.close()

def get_user_actions(action: str = None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if action:
        cursor.execute("SELECT movie_id FROM user_actions WHERE action = ?", (action,))
    else:
        cursor.execute("SELECT movie_id, action FROM user_actions")
    results = cursor.fetchall()
    conn.close()
    return results

if __name__ == "__main__":
    init_db()
