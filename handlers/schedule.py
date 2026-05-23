import logging

from telegram import Update
from telegram.ext import ContextTypes
from telegram.helpers import escape_markdown

from services.ics_service import ICSService
from services.notion_service import NotionService
from utils.helpers import format_datetime_display

logger  = logging.getLogger(__name__)
notion  = NotionService()
ics_svc = ICSService()


async def process_schedule(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    data: dict,
) -> None:
    title       = data.get("title", "行程")
    dt_str      = data.get("datetime", "")
    description = data.get("description", "")

    notion_url = ""
    errors     = []

    try:
        notion_url = await notion.add_schedule(title, dt_str, description)
    except Exception as e:
        logger.error(f"Notion 写入失败: {e}")
        errors.append(f"Notion：{e}")

    safe_title = escape_markdown(title, version=1)
    safe_desc  = escape_markdown(description, version=1) if description else ""

    dt_display = format_datetime_display(dt_str)
    reply = f"✅ 行程已安排！\n\n📋 标题：{safe_title}\n📅 时间：{dt_display}"
    if description:
        reply += f"\n📝 备注：{safe_desc}"
    if notion_url:
        reply += f"\n\n📌 [Notion 查看]({notion_url})"
    if errors:
        reply += "\n⚠️ 同步失败：\n" + "\n".join(f"  • {escape_markdown(e, version=1)}" for e in errors)

    await update.message.reply_text(
        reply,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )

    # 发送两种日历链接
    try:
        gcal_url = ics_svc.get_gcal_url(title, dt_str, description)
        ics_url  = await ics_svc.get_ics_url(title, dt_str, description)
        await update.message.reply_text(
            f"🗓 [加入 Google 日历]({gcal_url})  _(Telegram 内直接可用)_\n"
            f"📥 [下载 .ics]({ics_url})  _(Safari 打开自动加入 iPhone 日历)_",
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )
    except Exception as e:
        logger.error(f"日历链接生成失败: {e}")
        await update.message.reply_text(f"⚠️ 日历链接生成失败：{e}")
