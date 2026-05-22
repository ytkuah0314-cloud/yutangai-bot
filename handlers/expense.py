import logging

from telegram import Update
from telegram.ext import ContextTypes

from services.notion_service import NotionService
from utils.helpers import format_amount, format_date_display

logger = logging.getLogger(__name__)
notion = NotionService()


async def process_expense(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    data: dict,
) -> None:
    amount      = float(data.get("amount", 0))
    currency    = data.get("currency", "MYR")
    category    = data.get("category", "其他")
    description = data.get("description", "消费")
    date_str    = data.get("date", "")

    notion_url = ""
    try:
        notion_url = await notion.add_expense(
            amount, currency, category, description, date_str
        )
    except Exception as e:
        logger.error(f"Notion 写入失败: {e}")
        await update.message.reply_text(
            f"⚠️ 记录失败，Notion 写入出错：{e}\n\n"
            f"识别结果：{currency} {format_amount(amount)} · {category} · {description}"
        )
        return

    date_display = format_date_display(date_str)
    reply = (
        f"✅ 已记录！\n\n"
        f"💰 金额：{currency} {format_amount(amount)}\n"
        f"🏷️ 类别：{category}\n"
        f"📝 备注：{description}\n"
        f"📅 日期：{date_display}"
    )
    if notion_url:
        reply += f"\n\n📊 [在 Notion 查看]({notion_url})"

    await update.message.reply_text(reply, parse_mode="Markdown", disable_web_page_preview=True)
