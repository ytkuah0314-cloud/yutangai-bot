import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram
    TELEGRAM_TOKEN             = os.environ["TELEGRAM_BOT_TOKEN"]
    TELEGRAM_ALLOWED_USER_ID   = int(os.environ.get("TELEGRAM_ALLOWED_USER_ID", "0"))

    # Claude / Anthropic
    ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
    CLAUDE_MODEL      = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    # Notion
    NOTION_TOKEN          = os.environ["NOTION_TOKEN"]
    NOTION_EXPENSE_DB_ID  = os.environ["NOTION_EXPENSE_DB_ID"]
    NOTION_SCHEDULE_DB_ID = os.environ["NOTION_SCHEDULE_DB_ID"]

    # Google Calendar
    GOOGLE_CALENDAR_ID      = os.environ.get("GOOGLE_CALENDAR_ID", "primary")
    GOOGLE_CREDENTIALS_JSON = os.environ.get("GOOGLE_CREDENTIALS_JSON", "")
    GOOGLE_TOKEN_JSON       = os.environ.get("GOOGLE_TOKEN_JSON", "")

    # 通用
    TIMEZONE         = os.environ.get("TIMEZONE", "Asia/Kuala_Lumpur")
    DEFAULT_CURRENCY = os.environ.get("DEFAULT_CURRENCY", "MYR")
