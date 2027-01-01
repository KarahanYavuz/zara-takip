import os
import requests
from playwright.sync_api import sync_playwright

# Takip etmek istediğin tüm ürün ve bedenler
PRODUCTS = [
    {
        "url": "https://www.zara.com/tr/tr/regular-fit-triko-polo-t-shirt-p00304427.html?v1=545461878&v2=2585095",
        "size": "XL",
    },
    {
        "url": "https://www.zara.com/tr/tr/regular-fit-triko-polo-t-shirt-p00304427.html?v1=545461878&v2=2585095",
        "size": "L",
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-kollu-bol-kesim-t-shirt-p03641837.html?v1=562548491",
        "size": "S",
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-kollu-bol-kesim-t-shirt-p03641837.html?v1=562548491",
        "size": "M",
    },
     {
        "url": "https://www.zara.com/tr/tr/uzun-kollu-bol-kesim-t-shirt-p03641837.html?v1=562548493",
        "size": "S",
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-kollu-bol-kesim-t-shirt-p03641837.html?v1=562548493",
        "size": "M",
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-duz-pantolon-p03641839.html?v1=562548495",
        "size": "S",
    },
]

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message})

def check_stock():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        for product in PRODUCTS:
            url = product["url"]
            target_size = product["size"]
            print(f"Kontrol ediliyor: {url} (Beden: {target_size})")

            page.goto(url, wait_until="networkidle", timeout=60000)
            size_elements = page.locator("button, li, div").filter(has_text=target_size)
            count = size_elements.count()

            found = False
            for i in range(count):
                el = size_elements.nth(i)
                text = (el.inner_text() or "").strip()
                classes = (el.get_attribute("class") or "").lower()
                if text == target_size and "out-of-stock" not in classes and "disabled" not in classes:
                    send_telegram(f"Stok geldi! Beden: {target_size}\n{url}")
                    print(f"Stok bulundu ve bildirim gönderildi: {target_size}")
                    found = True
                    break

            if not found:
                print(f"Henüz stok yok: {target_size}")

        browser.close()

if __name__ == "__main__":
    check_stock()
      
