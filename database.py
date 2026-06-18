import aiosqlite
import json
from datetime import datetime, date
from config import DB_PATH


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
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
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_date TEXT,
                day_number INTEGER,
                week_number INTEGER,
                difficulty INTEGER,
                vocab_quiz_score INTEGER,
                main_task_score INTEGER,
                dictation_accuracy REAL,
                time_spent_sec INTEGER,
                completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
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
        await db.execute("""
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
        await db.commit()


async def get_user(user_id: int) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def register_user(user_id: int, username: str, first_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, first_name) VALUES (?, ?, ?)",
            (user_id, username, first_name),
        )
        await db.commit()


async def update_user_state(user_id: int, state: str, state_data: dict = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET state = ?, state_data = ? WHERE user_id = ?",
            (state, json.dumps(state_data or {}), user_id),
        )
        await db.commit()


async def get_user_state(user_id: int) -> tuple[str, dict]:
    user = await get_user(user_id)
    if not user:
        return "idle", {}
    return user["state"], json.loads(user["state_data"] or "{}")


async def advance_user_day(user_id: int):
    user = await get_user(user_id)
    if not user:
        return
    current_day = user["current_day"]
    current_week = user["current_week"]
    if current_day >= 6:
        new_day = 1
        new_week = current_week + 1
    else:
        new_day = current_day + 1
        new_week = current_week
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET current_day = ?, current_week = ? WHERE user_id = ?",
            (new_day, new_week, user_id),
        )
        await db.commit()


async def update_difficulty(user_id: int, weekly_score: int):
    user = await get_user(user_id)
    if not user:
        return
    current = user["difficulty_level"]
    if weekly_score >= 8:
        new_level = min(3, current + 1)
    elif weekly_score <= 4:
        new_level = max(-1, current - 1)
    else:
        new_level = current
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET difficulty_level = ? WHERE user_id = ?",
            (new_level, user_id),
        )
        await db.commit()
    return new_level


async def create_session(user_id: int, day_number: int, week_number: int, difficulty: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """INSERT INTO sessions (user_id, session_date, day_number, week_number, difficulty)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, date.today().isoformat(), day_number, week_number, difficulty),
        )
        await db.commit()
        return cur.lastrowid


async def save_task_response(
    user_id: int,
    session_id: int,
    task_type: str,
    user_answer: str,
    ai_feedback: str,
    grammar_score: int = 0,
    vocab_score: int = 0,
    relevance_score: int = 0,
    structure_score: int = 0,
):
    total = grammar_score + vocab_score + relevance_score + structure_score
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO task_responses
               (user_id, session_id, task_type, user_answer, ai_feedback,
                grammar_score, vocab_score, relevance_score, structure_score, total_score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, session_id, task_type, user_answer, ai_feedback,
             grammar_score, vocab_score, relevance_score, structure_score, total),
        )
        await db.commit()
    return total


async def save_weekly_test(user_id: int, week_number: int, score: int,
                            weak_topics: list, strong_topics: list, next_week_focus: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO weekly_tests (user_id, week_number, score, weak_topics, strong_topics, next_week_focus)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, week_number, score,
             json.dumps(weak_topics, ensure_ascii=False),
             json.dumps(strong_topics, ensure_ascii=False),
             next_week_focus),
        )
        await db.commit()


async def get_user_progress(user_id: int) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT AVG(total_score) as avg_score, COUNT(*) as total_tasks
               FROM task_responses WHERE user_id = ?""",
            (user_id,),
        ) as cur:
            row = await cur.fetchone()
            avg_score = row["avg_score"] or 0
            total_tasks = row["total_tasks"] or 0

        async with db.execute(
            """SELECT score, week_number FROM weekly_tests
               WHERE user_id = ? ORDER BY completed_at DESC LIMIT 3""",
            (user_id,),
        ) as cur:
            recent_tests = [dict(r) for r in await cur.fetchall()]

        async with db.execute(
            """SELECT AVG(time_spent_sec) as avg_time FROM sessions
               WHERE user_id = ? AND completed = 1""",
            (user_id,),
        ) as cur:
            t = await cur.fetchone()
            avg_time = int(t["avg_time"] or 0)

    return {
        "avg_score": round(avg_score, 1),
        "total_tasks": total_tasks,
        "recent_tests": recent_tests,
        "avg_time_sec": avg_time,
    }


async def get_all_active_users() -> list[int]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE active = 1") as cur:
            rows = await cur.fetchall()
            return [r[0] for r in rows]
