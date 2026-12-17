
import os
import requests
from bs4 import BeautifulSoup

# =========================
# Telegram 設定
# =========================

BOT_TOKEN = os.getenv("9172420472: AAHTSTJ75SIQEM0P1BHRmViZ3uhIHsBn2mA")
CHAT_ID = os.getenv("9193671045")

# =========================
# 台北市天氣設定
# =========================

LATITUDE = 25.0330
LONGITUDE = 121.5654

RAIN_THRESHOLD = 60

# 政府停班停課公告網址
DGPA_URL = "https://www.dgpa.gov.tw/typh/daily/nds.html"


# =========================
# Telegram 傳送訊息
# =========================

def send_telegram_message(message):

    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("找不到 Telegram Token 或 Chat ID")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = requests.post(
        url,
        data=data,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError("Telegram 傳送失敗")

    print("Telegram 訊息傳送成功！")


# =========================
# 第一項：天氣通知
# =========================

def check_weather():

    print("開始查詢台北市天氣...")

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "precipitation_probability_max",
        "timezone": "Asia/Taipei",
        "forecast_days": 1
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    weather = response.json()

    date = weather["daily"]["time"][0]

    rain_probability = weather["daily"][
        "precipitation_probability_max"
    ][0]

    print(f"日期：{date}")
    print(f"最高降雨機率：{rain_probability}%")

    if rain_probability is None:
        raise RuntimeError("無法取得降雨機率")

    if rain_probability > RAIN_THRESHOLD:

        message = (
            "☔ 台北市降雨提醒\n"
            f"日期：{date}\n"
            f"最高降雨機率：{rain_probability}%\n"
            "出門記得攜帶雨傘！"
        )

        send_telegram_message(message)

    else:

        print("降雨機率未超過 60%，不發送通知。")


# =========================
# 第二項：停班停課通知
# =========================

def check_suspension():

    print("開始查詢台灣停班停課公告...")

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(
        DGPA_URL,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.content,
        "html.parser"
    )

    # 尋找政府公告表格
    rows = soup.find_all("tr")

    taipei_status = None

    for row in rows:

        cells = row.find_all(["td", "th"])

        values = [
            cell.get_text(" ", strip=True)
            for cell in cells
        ]

        if len(values) < 2:
            continue

        city = values[0]
        status = values[1]

        if city in ["臺北市", "台北市"]:

            taipei_status = status
            break

    # 確認是否有公告
    if taipei_status is not None:

        message = (
            "📢 台北市停班停課公告\n"
            f"公告內容：{taipei_status}\n"
            "資料來源：行政院人事行政總處"
        )

        send_telegram_message(message)

        print("已取得台北市公告。")

    else:

        page_text = soup.get_text(" ", strip=True)

        if "無停班停課訊息" in page_text:

            print("目前沒有停班停課公告。")

        else:

            raise RuntimeError(
                "無法辨識政府公告格式，請人工確認官方網站。"
            )


# =========================
# 主程式
# =========================

if __name__ == "__main__":

    print("===== 自動通知系統開始 =====")

    # 天氣查詢
    try:
        check_weather()

    except Exception as error:
        print("天氣查詢發生錯誤：", error)

    # 停班停課查詢
    try:
        check_suspension()

    except Exception as error:
        print("停班停課查詢發生錯誤：", error)

    print("===== 自動通知系統結束 =====")
