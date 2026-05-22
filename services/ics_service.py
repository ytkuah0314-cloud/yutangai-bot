import uuid
from datetime import datetime, timedelta, timezone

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
        dtstamp  = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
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
        folded = self._fold(ics)
        return folded.encode("utf-8")

    def _parse_dt(self, dt_str: str) -> datetime:
        # 带 Z 后缀 = UTC
        if dt_str.endswith("Z"):
            clean = dt_str[:-1]
            dt = datetime.fromisoformat(clean)
            return pytz.utc.localize(dt)
        # 带 +HH:MM 偏移（跳过日期部分检查）
        if len(dt_str) > 10 and "+" in dt_str[10:]:
            return datetime.fromisoformat(dt_str)
        # 无时区
        clean = dt_str
        if "T" in clean:
            dt = datetime.fromisoformat(clean)
        else:
            dt = datetime.fromisoformat(clean).replace(hour=9, minute=0)
        if dt.tzinfo is None:
            dt = self.tz.localize(dt)
        return dt

    @staticmethod
    def _esc(text: str) -> str:
        return (text
            .replace("\\", "\\\\")
            .replace("\r\n", "\\n")
            .replace("\r", "")
            .replace("\n", "\\n")
            .replace(",", "\\,")
            .replace(";", "\\;")
        )

    @staticmethod
    def _fold(ics_str: str) -> str:
        """RFC 5545 §3.1：超过75字节的行必须折叠（CRLF + 空格）。"""
        result = []
        for line in ics_str.split("\r\n"):
            encoded = line.encode("utf-8")
            if len(encoded) <= 75:
                result.append(line)
                continue
            chunks = []
            while len(line.encode("utf-8")) > 75:
                cut = 75
                while len(line[:cut].encode("utf-8")) > 75:
                    cut -= 1
                chunks.append(line[:cut])
                line = " " + line[cut:]
            chunks.append(line)
            result.append("\r\n".join(chunks))
        return "\r\n".join(result)
