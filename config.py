import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

TIMEZONE = "Asia/Almaty"
DAILY_SEND_HOUR = 7
DAILY_SEND_MINUTE = 0

DB_PATH = "lawyer_bot.db"

CLAUDE_MODEL = "claude-haiku-4-5-20251001"

DIFFICULTY_LABELS = {
    -1: "Упрощённый (ниже A2)",
    0: "Стандартный A2-B1",
    1: "Повышенный B1",
    2: "Продвинутый B1+",
    3: "Высокий B2",
}
