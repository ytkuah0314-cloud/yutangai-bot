import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import httpx
import pytz

from config import Config

_BUCKET = "calendar-events"


class ICSService:
    def __init__(self):
        self.tz      = pytz.timezone(Config.TIMEZONE)
        self._base   = Config.SUPABASE_URL
        self._key    = Config.SUPABASE_SECRET_KEY

    def get_gcal_url(self, title: str, dt_str: str, description: str = "") -> str:
        """生成 Google Calendar 一键添加事件链接（任何浏览器直接可用）。"""
        local_dt = self._parse_dt(dt_str)
        utc_dt   = local_dt.astimezone(pytz.utc)
        end_dt   = utc_dt + timedelta(hours=1)
        start    = utc_dt.strftime("%Y%m%dT%H%M%SZ")
        end      = end_dt.strftime("%Y%m%dT%H%M%SZ")
        params   = f"action=TEMPLATE&text={quote(title)}&dates={start}/{end}"
        if description:
            params += f"&details={quote(description)}"
        return f"https://calendar.google.com/calendar/render?{params}"

    async def get_ics_url(self, title: str, dt_str: str, description: str = "") -> str:
        """上传 .ics 到 Supabase Storage，返回公开 HTTPS 链接（Safari 打开自动加入日历）。"""
        ics_bytes = self.generate(title, dt_str, description)
        filename  = f"{uuid.uuid4()}.ics"
        headers   = {
            "apikey":                 self._key,
            "Authorization":          f"Bearer {self._key}",
            "Content-Type":           "text/calendar; charset=utf-8",
            "x-upsert":               "true",
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{self._base}/storage/v1/object/{_BUCKET}/{filename}",
                headers=headers,
                content=ics_bytes,
            )
            resp.raise_for_status()
        return f"{self._base}/storage/v1/object/public/{_BUCKET}/{filename}"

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

    async def get_calendar_page_url(self, title: str, dt_str: str, description: str = "") -> str:
        """
        生成 .ics 并上传，同时生成一个 HTML 中转页面。
        用户在 Telegram 点击 HTTPS 链接 → 页面自动跳转 webcal://
        → iOS 弹出「加入日历」提示框，一键加入。
        """
        ics_bytes = self.generate(title, dt_str, description)
        file_id   = str(uuid.uuid4())
        ics_path  = f"{file_id}.ics"
        html_path = f"{file_id}.html"

        base_url    = self._base.replace("https://", "")
        webcal_url  = f"webcal://{base_url}/storage/v1/object/public/{_BUCKET}/{ics_path}"
        public_https = f"https://{base_url}/storage/v1/object/public/{_BUCKET}/{ics_path}"

        html = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>加入日历</title>
<script>
  // iOS WKWebView 支持 webcal:// 协议跳转
  setTimeout(function(){{window.location.href='{webcal_url}';}}, 100);
</script>
<style>
* {{box-sizing:border-box;margin:0;padding:0}}
body {{font-family:-apple-system,sans-serif;background:#f2f2f7;
       display:flex;align-items:center;justify-content:center;min-height:100vh}}
.card {{background:#fff;border-radius:20px;padding:36px 28px;text-align:center;
        max-width:340px;width:90%;box-shadow:0 4px 24px rgba(0,0,0,.08)}}
.icon {{font-size:56px;margin-bottom:16px}}
h2 {{font-size:20px;color:#1c1c1e;margin-bottom:8px}}
p {{font-size:14px;color:#6c6c70;margin-bottom:28px;line-height:1.5}}
.btn {{display:block;background:#007aff;color:#fff;text-decoration:none;
       padding:15px;border-radius:14px;font-weight:700;font-size:17px;
       margin-bottom:12px}}
.btn-alt {{display:block;color:#007aff;text-decoration:none;
           font-size:14px;padding:8px}}
</style>
</head>
<body>
<div class="card">
  <div class="icon">📅</div>
  <h2>加入 iPhone 日历</h2>
  <p>正在跳转…如未自动跳转，<br>请点击下方按钮</p>
  <a class="btn" href="{webcal_url}">立即加入日历</a>
  <a class="btn-alt" href="{public_https}">下载 .ics 文件</a>
</div>
</body>
</html>""".encode("utf-8")

        base_h = {"apikey": self._key, "Authorization": f"Bearer {self._key}"}
        async with httpx.AsyncClient(timeout=15) as client:
            await client.post(
                f"{self._base}/storage/v1/object/{_BUCKET}/{ics_path}",
                headers={**base_h, "Content-Type": "text/calendar; charset=utf-8"},
                content=ics_bytes,
            )
            resp = await client.post(
                f"{self._base}/storage/v1/object/{_BUCKET}/{html_path}",
                headers={**base_h, "Content-Type": "text/html; charset=utf-8"},
                content=html,
            )
            resp.raise_for_status()

        return f"https://{base_url}/storage/v1/object/public/{_BUCKET}/{html_path}"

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
