import requests
import re
import time
import os
import threading
import tempfile

TOKEN_FILE = os.environ.get(
    "TELEGRAM_BOT_TOKEN_FILE",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".telegram_bot_token"),
)

def load_token():
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("BOT_TOKEN")
    if token and token.strip():
        return token.strip()

    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            token = f.read().strip()
    except FileNotFoundError:
        token = ""

    if not token:
        raise RuntimeError(
            "Telegram bot token is missing. Set TELEGRAM_BOT_TOKEN or create "
            f"{TOKEN_FILE}."
        )

    return token

# 配置資訊
TOKEN = load_token()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
CHECK_INTERVAL = int(os.environ.get("CHECK_INTERVAL", "3600"))
STATUS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "status.txt")

# 模擬一般瀏覽器的 User-Agent（Chrome 精簡版 UA 格式：主版本號 + .0.0.0）
CHROME_MAJOR = 120
HEADERS = {"User-Agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{CHROME_MAJOR}.0.0.0 Safari/537.36"}

# 警戒等級定義說明
LEVEL_INFO = {
    "Level 1": "✅ **常規預防**：最安全等級，注意一般安全即可。",
    "Level 2": "⚠️ **高度警惕**：風險增加，需注意局勢變化與安全維護。",
    "Level 3": "❌ **重新考慮**：因嚴重安全風險，應避免非必要旅行。",
    "Level 4": "🚫 **切勿前往**：最高威脅，極度危險，不應前往。"
}

def get_us_status():
    try:
        res = requests.get("https://travel.state.gov/content/travel/en/international-travel/International-Travel-Country-Information-Pages/Taiwan.html", headers=HEADERS, timeout=20)
        match = re.search(r"Level \d:[^\"<]+", res.text)
        return match.group(0).strip() if match else "Level 1: Exercise Normal Precautions"
    except: return "連線失敗 (US)"

def get_ca_status():
    try:
        res = requests.get("https://travel.gc.ca/destinations/taiwan", headers=HEADERS, timeout=20)
        if "Exercise a high degree of caution" in res.text: return "Level 2: Exercise a high degree of caution"
        if "Take normal security precautions" in res.text: return "Level 1: Take normal security precautions"
        return "無法取得等級 (CA)"
    except: return "連線失敗 (CA)"

def send_tg_msg(text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"})

# 解析當前等級屬於哪一類，並回傳說明
def get_level_desc(status_text):
    for lv in LEVEL_INFO:
        if lv in status_text:
            return LEVEL_INFO[lv]
    return "暫無詳細說明"

def load_status():
    status = {}
    try:
        with open(STATUS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                country, sep, value = line.strip().partition(":")
                if sep and country and value:
                    status[country] = value
    except FileNotFoundError:
        pass
    return status

def save_status(status):
    directory = os.path.dirname(STATUS_FILE)
    fd, tmp_path = tempfile.mkstemp(prefix=".status.", dir=directory, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for country in ("US", "CA"):
                if country in status:
                    f.write(f"{country}:{status[country]}\n")
        os.replace(tmp_path, STATUS_FILE)
    except Exception:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise

def handle_commands():
    last_update_id = 0
    while True:
        try:
            # 獲取最新訊息
            response = requests.get(f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={last_update_id + 1}", timeout=10).json()
            for update in response.get("result", []):
                last_update_id = update["update_id"]
                msg = update.get("message", {})
                text = msg.get("text", "")
                user_id = str(msg.get("from", {}).get("id", ""))

                # 支援中文指令
                if user_id == CHAT_ID and (text == "/目前狀態" or text == "/status"):
                    us, ca = get_us_status(), get_ca_status()
                    res_msg = (
                        f"📊 **台灣旅遊警戒即時報告**\n"
                        f"━━━━━━━━━━━━━━━\n"
                        f"🇺🇸 **美國 (US):** `{us}`\n"
                        f"💡 {get_level_desc(us)}\n\n"
                        f"🇨🇦 **加拿大 (CA):** `{ca}`\n"
                        f"💡 {get_level_desc(ca)}\n"
                        f"━━━━━━━━━━━━━━━\n"
                        f"🕒 _查詢時間：{time.strftime('%Y-%m-%d %H:%M:%S')}_"
                    )
                    send_tg_msg(res_msg)
        except: pass
        time.sleep(2)

def auto_check():
    last_status = load_status()
    while True:
        us, ca = get_us_status(), get_ca_status()
        changed = False
        for country, status in [("US", us), ("CA", ca)]:
            if "失敗" not in status:
                previous = last_status.get(country)
                if previous and previous != status:
                    msg = f"🔔 **警戒變動通知 ({country})**\n\n最新狀態：`{status}`\n\n說明：{get_level_desc(status)}"
                    send_tg_msg(msg)
                last_status[country] = status
                changed = True
        if changed:
            save_status(last_status)
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    threading.Thread(target=auto_check, daemon=True).start()
    handle_commands()
