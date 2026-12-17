
import os
import requests

# 讀取 GitHub Secrets
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def send_telegram_message(message):
    """透過 Telegram Bot 傳送訊息"""

    if not BOT_TOKEN or not CHAT_ID:
        print("錯誤：找不到 Telegram Token 或 Chat ID")
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = requests.post(url, data=data, timeout=20)

    if response.status_code == 200:
        print("Telegram 訊息傳送成功！")
    else:
        print("傳送失敗：", response.text)


# 測試 Telegram Bot
if __name__ == "__main__":
    send_telegram_message(
        "🎉 Telegram Bot 測試成功！\n"
        "台北市天氣及停班停課自動通知系統準備啟動。"
    )
