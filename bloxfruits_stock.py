import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta

# Lấy link Webhook từ GitHub Secrets
WEBHOOK_URL = os.environ.get("https://discord.com/api/webhooks/1585848027174666374/KY7Q8Ox69OTSnRnHuVr9_hVExde07aCWQikMrDLLEuV1DDPinNxuJYMkTlBDyowlR62-")
SOURCE_URL = "https://bloxfruitsvalues.com/stock"

def get_blox_fruits_stock():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(SOURCE_URL, headers=headers, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        normal_fruits = []
        mirage_fruits = []

        text_content = soup.get_text("\n", strip=True).splitlines()
        current_mode = None
        for line in text_content:
            low = line.lower()
            if "normal stock" in low or "current stock" in low:
                current_mode = "normal"
                continue
            elif "mirage stock" in low:
                current_mode = "mirage"
                continue
            elif "next stock" in low or "faq" in low or "footer" in low:
                current_mode = None
                continue

            if current_mode == "normal" and len(line) < 40:
                if line not in normal_fruits and "$" not in line and "stock" not in low:
                    normal_fruits.append(line)
            elif current_mode == "mirage" and len(line) < 40:
                if line not in mirage_fruits and "$" not in line and "stock" not in low:
                    mirage_fruits.append(line)

        return normal_fruits[:10], mirage_fruits[:10]
    except Exception as e:
        print(f"[Lỗi lấy dữ liệu]: {e}")
        return [], []

def send_to_discord(normal, mirage):
    if not WEBHOOK_URL:
        print("Thiếu DISCORD_WEBHOOK_URL trong GitHub Secrets!")
        return

    # Đổi sang giờ Việt Nam (UTC+7)
    vn_tz = timezone(timedelta(hours=7))
    now = datetime.now(vn_tz).strftime("%H:%M - %d/%m/%Y")

    normal_text = "\n".join([f"• {f}" for f in normal]) if normal else "Không lấy được dữ liệu"
    mirage_text = "\n".join([f"• {f}" for f in mirage]) if mirage else "Không lấy được dữ liệu"

    payload = {
        "username": "Blox Fruits Stock Bot",
        "embeds": [
            {
                "title": "🍎 Cập Nhật Stock Trái Ác Quỷ Blox Fruits",
                "color": 0x00FF99,
                "fields": [
                    {
                        "name": "📦 Normal Stock (4 tiếng/lần)",
                        "value": normal_text,
                        "inline": True
                    },
                    {
                        "name": "🏝️ Mirage Stock (2 tiếng/lần)",
                        "value": mirage_text,
                        "inline": True
                    }
                ],
                "footer": {
                    "text": f"Cập nhật lúc {now} (GMT+7)"
                }
            }
        ]
    }

    res = requests.post(WEBHOOK_URL, json=payload, timeout=10)
    if res.status_code in (200, 204):
        print(f"[{now}] Đã gửi stock lên Discord thành công!")
    else:
        print(f"[Lỗi Discord Webhook]: {res.status_code} - {res.text}")

if __name__ == "__main__":
    normal, mirage = get_blox_fruits_stock()
    if normal or mirage:
        send_to_discord(normal, mirage)
    else:
        print("Không lấy được dữ liệu stock lần này.")
