"""
Google Calendar API 服务

授权方式：
1. 本地运行 python setup_google_auth.py 完成 OAuth 授权
2. 将生成的 token.json 内容填入环境变量 GOOGLE_TOKEN_JSON
3. 部署后 SDK 会自动用 refresh_token 续期，无需重复授权
"""

import asyncio
import json
from datetime import datetime, timedelta

import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from config import Config


class GoogleCalendarService:
    _SCOPES = ["https://www.googleapis.com/auth/calendar"]

    def __init__(self):
        self.tz       = pytz.timezone(Config.TIMEZONE)
        self._service = None

    def _get_service(self):
        if self._service:
            return self._service

        if not Config.GOOGLE_TOKEN_JSON:
            raise RuntimeError(
                "GOOGLE_TOKEN_JSON 未设置，请先运行 python setup_google_auth.py"
            )

        token_data = json.loads(Config.GOOGLE_TOKEN_JSON)
        creds      = Credentials.from_authorized_user_info(token_data, self._SCOPES)

        if not creds.valid:
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                raise RuntimeError("Google Calendar token 无效，请重新运行授权脚本")

        self._service = build("calendar", "v3", credentials=creds, cache_discovery=False)
        return self._service

    async def add_event(
        self,
        title:       str,
        dt_str:      str,
        description: str = "",
    ) -> str:
        """添加 Google Calendar 事件，返回事件 HTML 链接。"""

        def _sync() -> str:
            service = self._get_service()

            if "T" in dt_str:
                clean    = dt_str.replace("Z", "").split("+")[0]
                local_dt = datetime.fromisoformat(clean)
                if local_dt.tzinfo is None:
                    local_dt = self.tz.localize(local_dt)
                end_dt = local_dt + timedelta(hours=1)

                event = {
                    "summary":     title,
                    "description": description,
                    "start": {
                        "dateTime": local_dt.isoformat(),
                        "timeZone": Config.TIMEZONE,
                    },
                    "end": {
                        "dateTime": end_dt.isoformat(),
                        "timeZone": Config.TIMEZONE,
                    },
                }
            else:
                event = {
                    "summary":     title,
                    "description": description,
                    "start": {"date": dt_str},
                    "end":   {"date": dt_str},
                }

            result = (
                service.events()
                .insert(calendarId=Config.GOOGLE_CALENDAR_ID, body=event)
                .execute()
            )
            return result.get("htmlLink", "")

        return await asyncio.to_thread(_sync)
