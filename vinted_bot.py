import requests
import time
import json

with open("config.json") as f:
    cfg = json.load(f)

KEYWORDS = [k.lower() for k in cfg["keywords"]]
MAX_PRICE = cfg["max_price"]
BRAND = cfg["brand"].lower()
COUNTRIES = cfg["countries"]

TOKEN = cfg["telegram_token"]
CHAT_ID = cfg["telegram_chat_id"]

CHECK_INTERVAL = cfg["scan_interval_seconds"]

seen_items = set()

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    requests.post(url, data=data)

def item_matches(item):
    title = item.get("title", "").lower()
    price = float(item["price"]["amount"])
    brand = item.get("brand_title", "").lower()

    if brand != BRAND:
        return False

    if price > MAX_PRICE:
        return False

    if not any(k in title for k in KEYWORDS):
        return False

    return True

def scan_country(code):
    url = f"https://www.vinted.{code}/api/v2/catalog/items"
    params = {
        "search_text": "iphone",
        "brand_id": "",
        "currency": "EUR",
        "order": "newest_first",
        "page": 1
    }

    try:
        r = requests.get(url, params=params, timeout=5)
        data = r.json()
        return data.get("items", [])
    except:
        return []

def main():
    send_telegram("🔍 Bot Vinted démarré ! Recherche d'iPhone cassés ≤ 60€.")

    while True:
        for c in COUNTRIES:
            items = scan_country(c)

            for item in items:
                item_id = item["id"]

                if item_id in seen_items:
                    continue

                if item_matches(item):
                    link = item["url"]
                    price = item["price"]["amount"]
                    title = item["title"]

                    msg = f"📱 **NOUVELLE ANNONCE**\n\n🇪🇺 Pays : {c.upper()}\n💸 Prix : {price}€\n📝 Titre : {title}\n🔗 Lien : {link}"
                    send_telegram(msg)

                seen_items.add(item_id)

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
