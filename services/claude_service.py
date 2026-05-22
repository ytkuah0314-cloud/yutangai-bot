import json
import base64
from datetime import datetime

import anthropic
import pytz

from config import Config


class ClaudeService:
    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.model  = Config.CLAUDE_MODEL
        self.tz     = pytz.timezone(Config.TIMEZONE)

    def _system_blocks(self) -> list:
        """带 prompt cache 的 system prompt，减少重复 token 消耗。"""
        return [
            {
                "type": "text",
                "text": (
                    "你是一个私人财务和行程助理。分析用户消息并只返回 JSON，不包含任何 markdown 或额外文字。\n\n"

                    "## 记账识别\n"
                    "当用户描述消费或收入（含收据截图）时，返回：\n"
                    '{"intent":"expense","type":"expense或income","amount":数字,"category":"类别","account":"账户","description":"简短中文描述","date":"YYYY-MM-DD"}\n\n'
                    "type 规则：消费/支出/花/买 = expense；收入/赚/工资/收到钱/发工资 = income；默认 expense\n"
                    "expense category 只能从以下选择：餐饮、购物、住宿、娱乐、交通、医疗保险、话费、其他支出\n"
                    "income category 只能从以下选择：工资、兼职副业、投资理财、红包、其他收入\n"
                    "account 根据上下文推断，只能从以下选择：TouchNGo、银行卡、信用卡，默认「银行卡」\n"
                    "  - 提到 TNG/Touch/e-wallet/电子钱包 → TouchNGo\n"
                    "  - 提到 信用卡/credit card/刷卡 → 信用卡\n"
                    "  - 其他 → 银行卡\n"
                    "currency 规则：RM/rm = MYR（默认），date 根据当前时间计算绝对日期\n\n"

                    "## 行程识别\n"
                    "当用户描述行程安排时，返回：\n"
                    '{"intent":"schedule","title":"行程标题","datetime":"YYYY-MM-DDTHH:MM:SS","description":"可选备注"}\n\n'
                    "datetime 必须是绝对 ISO 格式，根据当前时间计算相对日期（如「下周三」「明天」）\n"
                    "若未提供时间，默认 09:00\n\n"

                    "## 无法识别\n"
                    '{"intent":"unknown","message":"原因说明"}\n\n'

                    "重要：只输出 JSON 对象，不加代码块，不加任何解释。"
                ),
                "cache_control": {"type": "ephemeral"},
            }
        ]

    async def classify_and_extract(
        self,
        text: str = None,
        image_data: bytes = None,
        image_mime: str = "image/jpeg",
    ) -> dict:
        now         = datetime.now(self.tz)
        current_str = now.strftime("%Y-%m-%d %H:%M（%A，马来西亚时间 UTC+8）")

        content = []

        if image_data:
            content.append(
                {
                    "type": "image",
                    "source": {
                        "type":       "base64",
                        "media_type": image_mime,
                        "data":       base64.standard_b64encode(image_data).decode("utf-8"),
                    },
                }
            )

        user_text = f"当前时间：{current_str}\n\n用户消息：{text or '（收据截图，请识别金额和类别）'}"
        content.append({"type": "text", "text": user_text})

        response = await self.client.messages.create(
            model=self.model,
            max_tokens=512,
            system=self._system_blocks(),
            messages=[{"role": "user", "content": content}],
        )

        raw = response.content[0].text.strip()
        # 防御性处理：去除可能的 markdown 代码块
        if raw.startswith("```"):
            raw = raw.strip("`").lstrip("json").strip()

        return json.loads(raw)
