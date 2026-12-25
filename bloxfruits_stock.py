import os
import re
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
        # Nhận diện 1 trái dựa trên việc dòng ngay sau tên trái là độ hiếm (Common/Uncommon/Rare/Legendary/Mythical)
        if i + 1 < len(lines) and lines[i + 1].strip() in RARITIES:
            name = line
            rarity = lines[i + 1].strip()
            price = ""
            # Tìm dòng giá Beli / Robux ngay gần đó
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

        # Tìm vị trí phân tách giữa Normal Stock và Mirage Stock thực sự (sau phần tiêu đề đầu trang)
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
            # Dự phòng nếu web đổi tiêu đề: lấy toàn bộ trái tìm được
            all_fruits = parse_fruits(lines)
            normal_fruits = all_fruits
            mirage_fruits = []

        return normal_fruits, mirage_
