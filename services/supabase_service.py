import httpx
from config import Config


class SupabaseService:
    def __init__(self):
        self._base = f"{Config.SUPABASE_URL}/rest/v1"
        self._headers = {
            "apikey":        Config.SUPABASE_SECRET_KEY,
            "Authorization": f"Bearer {Config.SUPABASE_SECRET_KEY}",
            "Content-Type":  "application/json",
            "Prefer":        "return=representation",
        }

    async def add_transaction(
        self,
        date:     str,
        type_:    str,
        category: str,
        amount:   float,
        account:  str,
        notes:    str = "",
    ) -> dict:
        """写入 transactions 表，返回已插入的行。"""
        payload = {
            "date":     date,
            "type":     type_,
            "category": category,
            "amount":   round(amount, 2),
            "account":  account,
            "notes":    notes,
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{self._base}/transactions",
                headers=self._headers,
                json=payload,
            )
            resp.raise_for_status()
            rows = resp.json()
            if not isinstance(rows, list):
                return {}
            return rows[0] if rows else {}
