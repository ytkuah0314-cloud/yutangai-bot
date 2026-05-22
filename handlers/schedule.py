import logging

from telegram import Update
from telegram.ext import ContextTypes

from services.notion_service import NotionService
from services.gcal_service import GoogleCalendarService
from utils.helpers import format_datetime_display

logger = logging.getLogger(__name__)
notion = NotionService()
gcal   = GoogleCalendarService()


async def process_schedule(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    data: dict,
) -> None:
    title       = data.get("title", "行程")
    dt_str      = data.get("datetime", "")
    description = data.get("description", "")

    notion_url = ""
    gcal_url   = ""
    errors     = []

    try:
        notion_url = await notion.add_schedule(title, dt_str, description)
    except Exception as e:
        logger.error(f"Notion 写入失败: {e}")
        errors.append(f"Notion：{e}")

    try:
        gcal_url = await gcal.add_event(title, dt_str, description)
    except Exception as e:
        logger.error(f"Google Calendar 写入失败: {e}")
        errors.append(f"Google Calendar：{e}")

    dt_display = format_datetime_display(dt_str)

    reply = f"✅ 行程已安排！\n\n📋 标题：{title}\n📅 时间：{dt_display}"
    if description:
        reply += f"\n📝 备注：{description}"

    synced = []
    if notion_url:
        synced.append(f"[Notion]({notion_url})")
    if gcal_url:
        synced.append(f"[Google Calendar]({gcal_url})")

    if synced:
        reply += f"\n\n📌 已同步：{' · '.join(synced)}"
    if errors:
        reply += f"\n⚠️ 部分同步失败：\n" + "\n".join(f"  • {e}" for e in errors)

    await update.message.reply_text(reply, parse_mode="Markdown", disable_web_page_preview=True)
