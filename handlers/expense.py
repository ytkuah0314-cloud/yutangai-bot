import logging

from telegram import Update
from telegram.ext import ContextTypes

from services.supabase_service import SupabaseService
from utils.helpers import format_amount, format_date_display

logger   = logging.getLogger(__name__)
supabase = SupabaseService()


async def process_expense(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    data: dict,
) -> None:
    amount   = float(data.get("amount", 0))
    type_    = data.get("type", "expense")        # 'income' 或 'expense'
    category = data.get("category", "其他支出")
    account  = data.get("account", "银行卡")
    notes    = data.get("description", "")
    date_str = data.get("date", "")

    try:
        await supabase.add_transaction(
            date=date_str,
            type_=type_,
            category=category,
            amount=amount,
            account=account,
            notes=notes,
        )
    except Exception as e:
        logger.error(f"Supabase 写入失败: {e}")
        await update.message.reply_text(
            f"⚠️ 记录失败，数据库写入出错：{e}\n\n"
            f"识别结果：RM {format_amount(amount)} · {category} · {notes}"
        )
        return

    type_icon    = "💸" if type_ == "expense" else "💰"
    date_display = format_date_display(date_str)

    await update.message.reply_text(
        f"✅ 已记录！\n\n"
        f"{type_icon} 金额：RM {format_amount(amount)}\n"
        f"🏷️ 类别：{category}\n"
        f"💳 账户：{account}\n"
        f"📝 备注：{notes}\n"
        f"📅 日期：{date_display}",
        parse_mode="Markdown",
    )
