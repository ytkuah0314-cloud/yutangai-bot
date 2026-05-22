import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram
    TELEGRAM_TOKEN           = os.environ["TELEGRAM_BOT_TOKEN"]
    TELEGRAM_ALLOWED_USER_ID = int(os.environ.get("TELEGRAM_ALLOWED_USER_ID", "0"))

    # Claude / Anthropic
    ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
    CLAUDE_MODEL      = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    # Notion（仅行程）
    NOTION_TOKEN          = os.environ["NOTION_TOKEN"]
    NOTION_SCHEDULE_DB_ID = os.environ["NOTION_SCHEDULE_DB"]

    # Supabase（记账）
    SUPABASE_URL        = os.environ["SUPABASE_URL"]
    SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]

    # 通用
    TIMEZONE         = os.environ.get("TIMEZONE", "Asia/Kuala_Lumpur")
    DEFAULT_CURRENCY = os.environ.get("DEFAULT_CURRENCY", "MYR")
