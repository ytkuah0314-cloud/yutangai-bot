import uuid
from datetime import datetime, timedelta

import pytz

from config import Config


class ICSService:
    def __init__(self):
        self.tz = pytz.timezone(Config.TIMEZONE)

    def generate(self, title: str, dt_str: str, description: str = "") -> bytes:
        """生成 .ics 格式的日历文件字节。"""
        local_dt = self._parse_dt(dt_str)
        utc_dt   = local_dt.astimezone(pytz.utc)
        end_dt   = utc_dt + timedelta(hours=1)

        dtstart  = utc_dt.strftime("%Y%m%dT%H%M%SZ")
        dtend    = end_dt.strftime("%Y%m%dT%H%M%SZ")
        dtstamp  = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        uid      = f"{uuid.uuid4()}@yutangai"

        safe_title = self._esc(title)
        safe_desc  = self._esc(description)

        ics = (
            "BEGIN:VCALENDAR\r\n"
            "VERSION:2.0\r\n"
            "PRODID:-//YuTangAi//Bot//ZH\r\n"
            "CALSCALE:GREGORIAN\r\n"
            "METHOD:PUBLISH\r\n"
            "BEGIN:VEVENT\r\n"
            f"DTSTART:{dtstart}\r\n"
            f"DTEND:{dtend}\r\n"
            f"DTSTAMP:{dtstamp}\r\n"
            f"UID:{uid}\r\n"
            f"SUMMARY:{safe_title}\r\n"
            f"DESCRIPTION:{safe_desc}\r\n"
            "END:VEVENT\r\n"
            "END:VCALENDAR\r\n"
        )
        return ics.encode("utf-8")

    def _parse_dt(self, dt_str: str) -> datetime:
        clean = dt_str.replace("Z", "").split("+")[0]
        if "T" in clean:
            dt = datetime.fromisoformat(clean)
        else:
            dt = datetime.fromisoformat(clean).replace(hour=9, minute=0)
        if dt.tzinfo is None:
            dt = self.tz.localize(dt)
        return dt

    @staticmethod
    def _esc(text: str) -> str:
        return text.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
