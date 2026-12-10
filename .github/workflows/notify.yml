import os
import json
import re
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta

# 1. 讀取 Telegram Token 與 Chat ID（沿用你已設定好的 GitHub Secrets，最安全）
# 若老師硬性要求直接寫死在程式內，才改成：token = "你的Token" / chat_id = "9227521793"
token = os.environ["TELEGRAM_BOT_TOKEN"]
chat_id = os.environ["TELEGRAM_CHAT_ID"]

# 取得台灣時間 (UTC+8)
tw_tz = timezone(timedelta(hours=8))
now_tw = datetime.now(tw_tz).strftime("%Y-%m-%d %H:%M:%S")

# ==========================================
# 任務一：取得 Open-Meteo 每日最高降雨機率（預設：新北市 25.0169, 121.4628）
# ==========================================
lat = 25.0169
lon = 121.4628
weather_url = (
    f"https://api.open-meteo.com/v1/forecast?"
    f"latitude={lat}&longitude={lon}&daily=precipitation_probability_max&timezone=Asia%2FTaipei"
)

req_weather = urllib.request.urlopen(weather_url, timeout=15)
weather_data = json.loads(req_weather.read().decode("utf-8"))
# 取得今日（索引 0）最高降雨機率
rain_prob = weather_data["daily"]["precipitation_probability_max"][0]

# 判斷是否超過 60%
if rain_prob is not None and rain_prob > 60:
    rain_msg = f"☔ 降雨機率高達 {rain_prob}%（超過 60%），出門請記得帶傘！"
else:
    rain_msg = f"🌤️ 今日最高降雨機率為 {rain_prob}%（未超過 60%），暫不需特別帶傘。"

# ==========================================
# 任務二：取得台灣行政院人事行政總處 停班停課訊息
# ==========================================
typhoon_url = "https://www.dgpa.gov.tw/typh/daily/nds.html"
try:
    req_typhoon = urllib.request.Request(
        typhoon_url, headers={"User-Agent": "Mozilla/5.0"}
    )
    html = urllib.request.urlopen(req_typhoon, timeout=15).read().decode("utf-8")
    # 去除 HTML 標籤並整理文字
    clean_text = re.sub(r"<[^>]+>", " ", html)
    clean_text = re.sub(r"\s+", " ", clean_text)

    if "無停班停課訊息" in clean_text or "目前無停班停課" in clean_text:
        typhoon_msg = "✅ 台灣目前無停班停課訊息，正常上班上課。"
    else:
        # 擷取網頁中與停班停課相關的公告段落
        match = re.search(r"天然災害停止上班及上課情形(.{0,180})", clean_text)
        summary = match.group(1).strip() if match else "請至人事行政總處官網確認最新縣市公告。"
        typhoon_msg = f"⚠️ 停班停課動態：{summary}\n網址：{typhoon_url}"
except Exception as e:
    typhoon_msg = f"ℹ️ 停班停課網頁查詢異常，請直接查看：{typhoon_url}"

# ==========================================
# 組合訊息並透過 Telegram Bot 自動傳送
# ==========================================
message = (
    f"📅 每日自動生活推播（{now_tw}）\n\n"
    f"【一、新北市降雨預報】\n{rain_msg}\n\n"
    f"【二、台灣停班停課訊息】\n{typhoon_msg}"
)

tg_url = f"https://api.telegram.org/bot{token}/sendMessage"
data = urllib.parse.urlencode({"chat_id": chat_id, "text": message}).encode("utf-8")
req_tg = urllib.request.Request(tg_url, data=data)

with urllib.request.urlopen(req_tg) as response:
    print("發送成功：", response.read().decode("utf-8"))
