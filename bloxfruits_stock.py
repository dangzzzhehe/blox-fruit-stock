import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta

WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")
SOURCE_URL = "https://bloxfruitsvalues.com/stock"

RARITIES = {"Common", "Uncommon", "Rare", "Legendary", "Mythical"}

def parse_fruits(lines):
    fruits = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if i + 1 < len(lines) and lines[i + 1].strip() in RARITIES:
            name = line
            rarity = lines[i + 1].strip()
            price = ""
            for j in range(i + 2, min(i + 6, len(lines))):
                if "Beli" in lines[j] or "Robux" in lines[j]:
                    price = lines[j].strip()
                    break
            item = f"**{name}** ({rarity})"
            if price:
                item += f" — {price}"
            if item not in fruits:
                fruits.append(item)
            i += 2
        else:
            i += 1
    return fruits

def get_blox_fruits_stock():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(SOURCE_URL, headers=headers, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        lines = [l.strip() for l in soup.get_text("\n", strip=True).splitlines() if l.strip()]

        normal_idx = -1
        mirage_idx = -1
        for idx, line in enumerate(lines):
            low = line.lower()
            if low == "normal stock" or low == "current stock":
                normal_idx = idx
            elif low == "mirage stock" and idx > normal_idx and normal_idx != -1:
                mirage_idx = idx
                break

        if normal_idx != -1 and mirage_idx != -1:
            normal_fruits = parse_fruits(lines[normal_idx:mirage_idx])
            mirage_fruits = parse_fruits(lines[mirage_idx:])
        else:
            all_fruits = parse_fruits(lines)
            normal_fruits = all_fruits
            mirage_fruits = []

        return normal_fruits, mirage_fruits
    except Exception as e:
        print(f"[Lỗi lấy dữ liệu]: {e}")
        return [], []

def send_to_discord(normal, mirage):
    if not WEBHOOK_URL:
        print("Thiếu DISCORD_WEBHOOK_URL trong GitHub Secrets!")
        return

    vn_tz = timezone(timedelta(hours=7))
    now = datetime.now(vn_tz).strftime("%H:%M - %d/%m/%Y")

    normal_text = "\n".join([f"• {f}" for f in normal]) if normal else "Không có dữ liệu"
    mirage_text = "\n".join([f"• {f}" for f in mirage]) if mirage else "Không có dữ liệu"

    payload = {
        "username": "Blox Fruits Stock Bot",
        "embeds": [
            {
                "title": "🍎 Cập Nhật Stock Trái Ác Quỷ Blox Fruits",
                "color": 0x00FF99,
                "fields": [
                    {
                        "name": f"📦 Normal Stock ({len(normal)} trái)",
                        "value": normal_text[:1024],
                        "inline": False
                    },
                    {
                        "name": f"🏝️ Mirage Stock ({len(mirage)} trái)",
                        "value": mirage_text[:1024],
                        "inline": False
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
