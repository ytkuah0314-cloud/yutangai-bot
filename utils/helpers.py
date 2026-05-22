from datetime import datetime

_WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def format_amount(amount: float) -> str:
    return f"{amount:,.2f}"


def format_date_display(date_str: str) -> str:
    try:
        clean = date_str.split("T")[0]
        dt    = datetime.strptime(clean, "%Y-%m-%d")
        return dt.strftime(f"%Y年%m月%d日（{_WEEKDAYS[dt.weekday()]}）")
    except Exception:
        return date_str


def format_datetime_display(dt_str: str) -> str:
    try:
        clean = dt_str.replace("Z", "").split("+")[0]
        if "T" not in clean:
            return format_date_display(clean)
        dt = datetime.fromisoformat(clean)
        return dt.strftime(f"%Y年%m月%d日（{_WEEKDAYS[dt.weekday()]}）%H:%M")
    except Exception:
        return dt_str
