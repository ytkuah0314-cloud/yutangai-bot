"""
Google Calendar 一次性授权脚本
在本地运行，生成 token.json，然后将内容填入 Railway 环境变量 GOOGLE_TOKEN_JSON

使用步骤：
1. 前往 https://console.cloud.google.com/apis/credentials
2. 创建 OAuth 2.0 客户端 ID（类型选"桌面应用"）
3. 下载 credentials.json 放到本目录
4. 运行：python setup_google_auth.py
5. 浏览器会弹出授权页面，登录并授权
6. 复制输出的 JSON 内容，填入 GOOGLE_TOKEN_JSON 环境变量
"""

import json
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def main() -> None:
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                print("❌ 找不到 credentials.json")
                print("   请先从 Google Cloud Console 下载 OAuth 凭据文件")
                print("   https://console.cloud.google.com/apis/credentials")
                return

            flow  = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as f:
            f.write(creds.to_json())

    print("\n✅ 授权成功！\n")
    print("=" * 60)
    print("将以下内容完整复制，填入 Railway 环境变量 GOOGLE_TOKEN_JSON：")
    print("=" * 60)
    with open("token.json") as f:
        content = f.read()
        # 压缩为单行方便粘贴
        print(json.dumps(json.loads(content), separators=(",", ":")))
    print("=" * 60)
    print("\n⚠️  token.json 含敏感信息，请勿提交到 Git")


if __name__ == "__main__":
    main()
