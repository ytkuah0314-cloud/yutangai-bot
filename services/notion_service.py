"""
Notion API 服务

记账数据库需要的属性（Property 名称和类型需与此处一致）：
  名称   → Title
  金额   → Number
  货币   → Select
  类别   → Select
  日期   → Date

行程数据库需要的属性：
  标题   → Title
  日期时间 → Date（开启 Include time）
  描述   → Rich Text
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

    async def add_expense(
        self,
        amount:      float,
        currency:    str,
        category:    str,
        description: str,
        date_str:    str,
    ) -> str:
        """写入记账数据库，返回 Notion 页面 URL。"""
        payload = {
            "parent": {"database_id": Config.NOTION_EXPENSE_DB_ID},
            "properties": {
                "名称":  {"title":  [{"text": {"content": description}}]},
                "金额":  {"number": amount},
                "货币":  {"select": {"name": currency}},
                "类别":  {"select": {"name": category}},
                "日期":  {"date":   {"start": date_str}},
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

    async def add_schedule(
        self,
        title:       str,
        dt_str:      str,
        description: str = "",
    ) -> str:
        """写入行程数据库，返回 Notion 页面 URL。"""
        # 补上马来西亚时区偏移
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
