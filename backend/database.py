# database.py
import sqlite3
from typing import List, Dict

class ChatDatabase:
    def __init__(self, db_name: str = "chat_history.db"):
        self.db_name = db_name
        self.init_db()

    def _get_connection(self):
        """Helper to create a fresh database connection."""
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
        CREATE TABLE IF NOT EXISTS threads (
            thread_id TEXT PRIMARY KEY,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

            cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id TEXT NOT NULL,
            role TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

            conn.commit()

    def save_message(self, thread_id: str, role: str, content: str):
        """Saves a single message (either user or assistant) to the database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (thread_id, role, content) VALUES (?, ?, ?)",
                (thread_id, role, content)
            )
            conn.commit()


    def create_thread(self, thread_id: str):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
            "INSERT OR IGNORE INTO threads(thread_id) VALUES(?)",
            (thread_id,)
        )

            conn.commit()


    def get_all_threads(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
        SELECT thread_id
        FROM threads
        ORDER BY created_at DESC
        """)

            rows = cursor.fetchall()

        return [row[0] for row in rows]

    def get_thread_history(self, thread_id: str) -> List[Dict[str, str]]:
        """Fetches all past messages for a specific thread ordered chronologically."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content FROM messages WHERE thread_id = ? ORDER BY id ASC",
                (thread_id,)
            )
            rows = cursor.fetchall()
            
        # Transform SQL rows into a clean list of dictionaries for FastAPI/Streamlit
        return [{"role": row[0], "content": row[1]} for row in rows]
    




    def delete_thread(self, thread_id: str):

        with self._get_connection() as conn:

            cursor = conn.cursor()

            # Delete messages
            cursor.execute(
                "DELETE FROM messages WHERE thread_id=?",
                (thread_id,)
            )

            # Delete thread
            cursor.execute(
                "DELETE FROM threads WHERE thread_id=?",
                (thread_id,)
            )

            conn.commit()