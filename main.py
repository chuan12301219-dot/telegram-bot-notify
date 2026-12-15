
import json
import re
import html
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timezone, timedelta

# Telegram Bot 設定
token = "8367626393:AAGLwl9Mzl06rGWRJz3_ym1cYc5WJj2_YzA"
chat_id = "8143357407"

# 取得台灣時間
tw_tz = timezone(timedelta(hours=8))
now_tw = datetime.now(tw_tz).strftime("%Y-%m-%d %H:%M:%S")

# ==========================================
# 一、新北市降雨預報
# ==========================================

lat = 25.0169
lon = 121.4628

weather_url = (
    "https://api.open-meteo.com/v1/forecast?"
    f"latitude={lat}&longitude={lon}"
    "&daily=precipitation_probability_max"
    "&timezone=Asia%2FTaipei"
    "&forecast_days=1"
)

try:
    with urllib.request.urlopen(weather_url, timeout=30) as response:
        weather_data = json.load(response)

    rain_prob = weather_data["daily"]["precipitation_probability_max"][0]

    print("今日最高降雨機率：", rain_prob)

    if rain_prob is None:
        rain_msg = "⚠️ 目前無法取得降雨機率。"

    elif rain_prob > 60:
        rain_msg = (
            f"☔ 降雨機率高達 {rain_prob}%"
            "（超過 60%），出門請記得帶傘！"
        )

    else:
        rain_msg = (
            f"🌤️ 今日最高降雨機率為 {rain_prob}%"
            "（未超過 60%），暫不需特別帶傘。"
        )

except Exception as e:
    print("天氣查詢失敗：", type(e).__name__)
    rain_msg = "⚠️ 今日降雨機率查詢失敗。"

# ==========================================
# 二、台灣停班停課訊息
# ==========================================

typhoon_url = "https://www.dgpa.gov.tw/typh/daily/nds.html"

try:
    req = urllib.request.Request(
        typhoon_url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        page = response.read().decode("utf-8", errors="replace")

    page = re.sub(
        r"<(script|style)\b[^>]*>.*?</\1>",
        "",
        page,
        flags=re.S | re.I
    )

    clean_text = re.sub(r"<[^>]+>", " ", page)
    clean_text = html.unescape(clean_text)
    clean_text = re.sub(r"\s+", "", clean_text)

    if (
        "無停班停課訊息" in clean_text
        or "目前無停班停課" in clean_text
    ):
        typhoon_msg = "✅ 官方目前顯示無停班停課訊息。"

    else:
        typhoon_msg = (
            "📢 請查看最新停班停課公告：\n"
            f"{typhoon_url}"
        )

except Exception as e:
    print("停班停課查詢失敗：", type(e).__name__)

    typhoon_msg = (
        "⚠️ 停班停課資訊查詢異常，請查看官方網站：\n"
        f"{typhoon_url}"
    )

# ==========================================
# 三、合併每日通知
# ==========================================

message = (
    f"📅 每日自動生活推播（{now_tw}）\n\n"
    f"【一、新北市降雨預報】\n"
    f"{rain_msg}\n\n"
    f"【二、台灣停班停課訊息】\n"
    f"{typhoon_msg}"
)

# ==========================================
# 四、Telegram Bot 自動傳送
# ==========================================

tg_url = f"https://api.telegram.org/bot{token}/sendMessage"

data = urllib.parse.urlencode({
    "chat_id": chat_id,
    "text": message
}).encode("utf-8")

req_tg = urllib.request.Request(
    tg_url,
    data=data,
    method="POST"
)

try:
    with urllib.request.urlopen(req_tg, timeout=30) as response:
        result = json.load(response)

    if not result.get("ok"):
        raise RuntimeError("Telegram 發送失敗")

    print("Telegram 訊息發送成功！")
    print("每日自動通知執行完成！")

except urllib.error.HTTPError as e:
    print("Telegram 錯誤代碼：", e.code)
    print("錯誤原因：", e.read().decode("utf-8", errors="replace"))
    raise SystemExit(1)

except Exception as e:
    print("Telegram 傳送失敗：", type(e).__name__)
    raise SystemExit(1)
