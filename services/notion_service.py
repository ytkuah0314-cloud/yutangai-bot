"""
Notion 行程数据库服务

行程数据库属性（与实际 Notion 数据库列名一致）：
  Name → Title
  Date → Date
  Text → Rich Text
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
                "标题": {"title":     [{"text": {"content": title}}]},
                "Date": {"date":      {"start": dt_str}},
                "Text": {"rich_text": [{"text": {"content": description}}]},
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
