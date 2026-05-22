"""
Notion 行程数据库服务

行程数据库需要的属性（Property 名称和类型需与此处一致）：
  标题    → Title
  日期时间 → Date（开启 Include time）
  描述    → Rich Text
"""

import httpx
from config import Config


class NotionService:
    _BASE = "https://api.notion.com/v1"

    def __init__(self):
        self._headers = {
            "Authorization":  f"Bearer {Config.NOTION_TOKEN}",
            "Content-Type":   "application/json",
            "Notion-Version": "2022-06-28",
        }

    async def add_schedule(
        self,
        title:       str,
        dt_str:      str,
        description: str = "",
    ) -> str:
        """写入行程数据库，返回 Notion 页面 URL。"""
        if "T" in dt_str and "+" not in dt_str and "Z" not in dt_str:
            dt_str += "+08:00"

        payload = {
            "parent": {"database_id": Config.NOTION_SCHEDULE_DB_ID},
            "properties": {
                "标题":    {"title":     [{"text": {"content": title}}]},
                "日期时间": {"date":      {"start": dt_str}},
                "描述":    {"rich_text": [{"text": {"content": description}}]},
            },
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{self._BASE}/pages",
                headers=self._headers,
                json=payload,
            )
            resp.raise_for_status()
            return resp.json().get("url", "")
