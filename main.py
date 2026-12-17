
import os
import requests

# Telegram 設定
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# 台北市經緯度
LATITUDE = 25.0330
LONGITUDE = 121.5654


def send_telegram_message(message):
    """傳送 Telegram 訊息"""

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()

    print("Telegram 訊息傳送成功！")


def get_weather():
    """取得台北市每日最高降雨機率"""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "precipitation_probability_max",
        "timezone": "Asia/Taipei",
        "forecast_days": 1
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    return response.json()


def main():

    weather = get_weather()

    date = weather["daily"]["time"][0]

    rain_probability = weather["daily"][
        "precipitation_probability_max"
    ][0]

    print(f"日期：{date}")
    print(f"台北市最高降雨機率：{rain_probability}%")

    # 判斷降雨機率是否超過 60%
    if rain_probability is not None and rain_probability > 60:

        message = (
            f"☔ 台北市降雨提醒\n"
            f"日期：{date}\n"
            f"最高降雨機率：{rain_probability}%\n"
            f"出門記得攜帶雨傘！"
        )

        send_telegram_message(message)

    else:
        print("降雨機率未超過 60%，不發送通知。")


if __name__ == "__main__":
    main()
