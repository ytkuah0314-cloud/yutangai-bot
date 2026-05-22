import asyncio
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from config import Config
from services.claude_service import ClaudeService
from handlers.expense import process_expense
from handlers.schedule import process_schedule

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

claude = ClaudeService()


# ── 鉴权 ──────────────────────────────────────────────────────
def _authorized(update: Update) -> bool:
    if not Config.TELEGRAM_ALLOWED_USER_ID:
        return True
    return update.effective_user.id == Config.TELEGRAM_ALLOWED_USER_ID


# ── /start ────────────────────────────────────────────────────
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _authorized(update):
        return
    await update.message.reply_text(
        "👋 你好！我是你的私人助理 Bot。\n\n"
        "📊 *记账*：直接发消费记录\n"
        "  例：`午饭RM25`  `打车15`  `咖啡 RM8.5`\n"
        "  或直接发收据截图 📷\n\n"
        "📅 *行程*：直接发行程安排\n"
        "  例：`下周三10点 Livive 拍摄`\n"
        "  例：`明天下午3点医生复诊`\n\n"
        "我会自动记录到 Supabase，行程同步到 Notion 并发给你日历文件 📆",
        parse_mode="Markdown",
    )


# ── 处理文字消息 ───────────────────────────────────────────────
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _authorized(update):
        return

    await context.bot.send_chat_action(update.effective_chat.id, "typing")

    try:
        data   = await claude.classify_and_extract(text=update.message.text)
        intent = data.get("intent", "unknown")

        if intent == "expense":
            await process_expense(update, context, data)
        elif intent == "schedule":
            await process_schedule(update, context, data)
        else:
            msg = data.get("message", "无法识别消息类型")
            await update.message.reply_text(
                f"🤔 {msg}\n\n"
                "记账示例：`午饭RM25`、`打车15`\n"
                "行程示例：`下周三10点开会`、`明天下午3点医生`",
                parse_mode="Markdown",
            )

    except Exception as e:
        logger.exception("handle_text 发生错误")
        await update.message.reply_text(f"❌ 处理失败：{e}")


# ── 处理图片（收据截图）─────────────────────────────────────────
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _authorized(update):
        return

    await context.bot.send_chat_action(update.effective_chat.id, "typing")

    try:
        photo      = update.message.photo[-1]          # 取最高分辨率
        photo_file = await photo.get_file()
        image_data = bytes(await photo_file.download_as_bytearray())
        caption    = update.message.caption or None

        data   = await claude.classify_and_extract(
            text=caption,
            image_data=image_data,
            image_mime="image/jpeg",
        )
        intent = data.get("intent", "unknown")

        if intent == "expense":
            await process_expense(update, context, data)
        else:
            await update.message.reply_text(
                "🤔 未能从图片识别出记账信息。\n"
                "请确认是收据/账单截图，或在图片说明里补充金额。"
            )

    except Exception as e:
        logger.exception("handle_photo 发生错误")
        await update.message.reply_text(f"❌ 图片处理失败：{e}")


# ── 主入口 ────────────────────────────────────────────────────
def main() -> None:
    app = Application.builder().token(Config.TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    logger.info("Bot 已启动，开始轮询…")
    # Python 3.12+ no longer auto-creates an event loop via get_event_loop()
    # in the main thread outside an async context; set one explicitly.
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
