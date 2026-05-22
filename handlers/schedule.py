import io
import logging

from telegram import InputFile, Update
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

    # 发送 .ics 日历文件
    try:
        ics_bytes = ics_svc.generate(title, dt_str, description)
        date_part = dt_str[:10] if len(dt_str) >= 10 else "unknown"
        filename  = f"event_{date_part}.ics"
        await update.message.reply_document(
            document=InputFile(io.BytesIO(ics_bytes), filename=filename),
            caption="📅 点击文件直接加入 iPhone 日历",
        )
    except Exception as e:
        logger.error(f"ICS 生成失败: {e}")
        await update.message.reply_text(f"⚠️ 日历文件生成失败：{e}")
