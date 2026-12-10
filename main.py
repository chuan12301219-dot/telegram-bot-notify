
import json
import re
import html
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta

# Telegram 設定
token = "請填入你的完整Token"
chat_id = "8143357407"

# 台灣時間
tw_tz = timezone(timedelta(hours=8))
now_tw = datetime.now(tw_tz).strftime("%Y-%m-%d %H:%M:%S")

# Telegram 傳送功能
def send_telegram(message):
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": message
    }).encode("utf-8")

    req = urllib.request.Request(url, data=data)

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            if not result.get("ok"):
                raise RuntimeError("Telegram API 回傳失敗")
            print("Telegram 訊息發送成功")
    except Exception:
        raise RuntimeError("Telegram 傳送失敗，請確認 Token 和 Chat ID") from None


# ==========================================
# 任務一：每日最高降雨機率
# ==========================================

def check_weather():
    # 新北市板橋區
    lat = 25.0169
    lon = 121.4628

    weather_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&daily=precipitation_probability_max"
        f"&timezone=Asia%2FTaipei"
        f"&forecast_days=1"
    )

    with urllib.request.urlopen(weather_url, timeout=30) as response:
        weather_data = json.loads(
            response.read().decode("utf-8")
        )

    rain_prob = weather_data["daily"][
        "precipitation_probability_max"
    ][0]

    if rain_prob is None:
        raise ValueError("無法取得降雨機率")

    print(f"今日最高降雨機率：{rain_prob}%")

    if rain_prob > 60:
        message = (
            f"☔ 今日帶傘提醒\n\n"
            f"📅 時間：{now_tw}\n"
            f"📍 地點：新北市板橋區\n"
            f"🌧️ 最高降雨機率：{rain_prob}%\n\n"
            f"降雨機率超過60%，出門記得帶傘！"
        )

        send_telegram(message)

    else:
        print("降雨機率未超過60%，不發送帶傘通知")


# ==========================================
# 任務二：台灣停班停課訊息
# ==========================================

def check_school_work():
    typhoon_url = "https://www.dgpa.gov.tw/typh/daily/nds.html"

    try:
        req = urllib.request.Request(
            typhoon_url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            page = response.read().decode(
                "utf-8", errors="replace"
            )

        page = re.sub(
            r"<(script|style)\b[^>]*>.*?</\1>",
            "",
            page,
            flags=re.S | re.I
        )

        clean_text = re.sub(r"<[^>]+>", " ", page)
        clean_text = html.unescape(clean_text)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        if not clean_text:
            raise ValueError("無法取得公告")

        typhoon_msg = (
            "📋 官方網頁文字摘要：\n"
            + clean_text[:2500]
        )

    except Exception:
        send_telegram(
            f"⚠️ 停班停課資訊查詢失敗\n"
            f"請直接查看官方公告：\n{typhoon_url}"
        )
        raise

    message = (
        f"📢 台灣停班停課資訊\n\n"
        f"📅 查詢時間：{now_tw}\n\n"
        f"{typhoon_msg}\n\n"
        f"🔗 官方公告：\n{typhoon_url}\n\n"
        f"實際停班停課情形以官方公告為準。"
    )

    send_telegram(message)


# ==========================================
# 執行兩項任務
# ==========================================

if __name__ == "__main__":
    failed = False

    for task in [check_weather, check_school_work]:
        try:
            task()
        except Exception:
            failed = True
            print(f"{task.__name__} 執行失敗")

    if failed:
        raise SystemExit(1)

    print("所有任務執行完成")
