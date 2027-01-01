import os
import requests
from playwright.sync_api import sync_playwright

# Takip etmek istediğin ürün linki ve bedeni buradan değiştirebilirsin
PRODUCT_URL = "https://www.zara.com/tr/tr/regular-fit-triko-polo-t-shirt-p00304427.html?v1=545461878&v2=2585095"
TARGET_SIZE = "XL"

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
        page.goto(PRODUCT_URL, wait_until="networkidle", timeout=60000)

        size_elements = page.locator("button, li, div").filter(has_text=TARGET_SIZE)
        count = size_elements.count()

        for i in range(count):
            el = size_elements.nth(i)
            text = (el.inner_text() or "").strip()
            classes = (el.get_attribute("class") or "").lower()
            if text == TARGET_SIZE and "out-of-stock" not in classes and "disabled" not in classes:
                send_telegram(f"Stok geldi! Beden: {TARGET_SIZE}\n{PRODUCT_URL}")
                print("Stok bulundu ve bildirim gönderildi.")
                browser.close()
                return

        print("Henüz stok yok.")
        browser.close()

if __name__ == "__main__":
    check_stock()
