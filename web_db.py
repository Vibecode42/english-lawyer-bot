"""
Synchronous SQLite layer for the web application.
Same schema/idea as database.py (used by the Telegram bot), but sync for Flask.
"""

import sqlite3
import json
from datetime import datetime, date
from config import DB_PATH


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _conn() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                first_name TEXT,
                active INTEGER DEFAULT 1,
                difficulty_level INTEGER DEFAULT 0,
                current_day INTEGER DEFAULT 1,
                current_week INTEGER DEFAULT 1,
                state TEXT DEFAULT 'idle',
                state_data TEXT DEFAULT '{}',
                registered_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS web_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_date TEXT,
                day_number INTEGER,
                week_number INTEGER,
                difficulty INTEGER,
                time_spent_sec INTEGER,
                completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS task_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id INTEGER,
                task_type TEXT,
                user_answer TEXT,
                ai_feedback TEXT,
                grammar_score INTEGER,
                vocab_score INTEGER,
                relevance_score INTEGER,
                structure_score INTEGER,
                total_score INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS weekly_tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                week_number INTEGER,
                score INTEGER,
                total_questions INTEGER DEFAULT 10,
                weak_topics TEXT,
                strong_topics TEXT,
                next_week_focus TEXT,
                completed_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()


def create_user(first_name: str = "Юрист") -> int:
    with _conn() as db:
        cur = db.execute(
            "INSERT INTO users (username, first_name) VALUES (?, ?)",
            ("web", first_name),
        )
        db.commit()
        return cur.lastrowid


def get_user(user_id: int) -> dict | None:
    with _conn() as db:
        row = db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_state(user_id: int, state: str, state_data: dict = None):
    with _conn() as db:
        db.execute(
            "UPDATE users SET state = ?, state_data = ? WHERE user_id = ?",
            (state, json.dumps(state_data or {}, ensure_ascii=False), user_id),
        )
        db.commit()


def get_state(user_id: int) -> tuple[str, dict]:
    user = get_user(user_id)
    if not user:
        return "idle", {}
    return user["state"], json.loads(user["state_data"] or "{}")


def advance_day(user_id: int):
    user = get_user(user_id)
    if not user:
        return
    if user["current_day"] >= 6:
        new_day, new_week = 1, user["current_week"] + 1
    else:
        new_day, new_week = user["current_day"] + 1, user["current_week"]
    with _conn() as db:
        db.execute(
            "UPDATE users SET current_day = ?, current_week = ? WHERE user_id = ?",
            (new_day, new_week, user_id),
        )
        db.commit()


def update_difficulty(user_id: int, weekly_score: int) -> tuple[int, int]:
    """Returns (old_level, new_level)."""
    user = get_user(user_id)
    if not user:
        return 0, 0
    current = user["difficulty_level"]
    if weekly_score >= 8:
        new_level = min(3, current + 1)
    elif weekly_score <= 4:
        new_level = max(-1, current - 1)
    else:
        new_level = current
    with _conn() as db:
        db.execute(
            "UPDATE users SET difficulty_level = ? WHERE user_id = ?",
            (new_level, user_id),
        )
        db.commit()
    return current, new_level


def create_session(user_id: int, day_number: int, week_number: int, difficulty: int) -> int:
    with _conn() as db:
        cur = db.execute(
            """INSERT INTO web_sessions (user_id, session_date, day_number, week_number, difficulty)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, date.today().isoformat(), day_number, week_number, difficulty),
        )
        db.commit()
        return cur.lastrowid


def complete_session(session_id: int, time_spent_sec: int):
    with _conn() as db:
        db.execute(
            "UPDATE web_sessions SET completed = 1, time_spent_sec = ? WHERE id = ?",
            (time_spent_sec, session_id),
        )
        db.commit()


def save_task_response(user_id, session_id, task_type, user_answer, ai_feedback,
                       grammar_score=0, vocab_score=0, relevance_score=0, structure_score=0):
    total = grammar_score + vocab_score + relevance_score + structure_score
    with _conn() as db:
        db.execute(
            """INSERT INTO task_responses
               (user_id, session_id, task_type, user_answer, ai_feedback,
                grammar_score, vocab_score, relevance_score, structure_score, total_score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, session_id, task_type, user_answer, ai_feedback,
             grammar_score, vocab_score, relevance_score, structure_score, total),
        )
        db.commit()
    return total


def save_weekly_test(user_id, week_number, score, weak_topics, strong_topics, next_week_focus):
    with _conn() as db:
        db.execute(
            """INSERT INTO weekly_tests (user_id, week_number, score, weak_topics, strong_topics, next_week_focus)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, week_number, score,
             json.dumps(weak_topics, ensure_ascii=False),
             json.dumps(strong_topics, ensure_ascii=False),
             next_week_focus),
        )
        db.commit()


def get_progress(user_id: int) -> dict:
    with _conn() as db:
        row = db.execute(
            "SELECT AVG(total_score) as avg_score, COUNT(*) as total_tasks FROM task_responses WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        avg_score = row["avg_score"] or 0
        total_tasks = row["total_tasks"] or 0

        tests = db.execute(
            "SELECT score, week_number, weak_topics, strong_topics, next_week_focus FROM weekly_tests WHERE user_id = ? ORDER BY completed_at DESC LIMIT 5",
            (user_id,),
        ).fetchall()
        recent_tests = []
        for t in tests:
            recent_tests.append({
                "score": t["score"],
                "week_number": t["week_number"],
                "weak_topics": json.loads(t["weak_topics"] or "[]"),
                "strong_topics": json.loads(t["strong_topics"] or "[]"),
                "next_week_focus": t["next_week_focus"],
            })

        t = db.execute(
            "SELECT AVG(time_spent_sec) as avg_time FROM web_sessions WHERE user_id = ? AND completed = 1",
            (user_id,),
        ).fetchone()
        avg_time = int(t["avg_time"] or 0)

    return {
        "avg_score": round(avg_score, 1),
        "total_tasks": total_tasks,
        "recent_tests": recent_tests,
        "avg_time_sec": avg_time,
    }
