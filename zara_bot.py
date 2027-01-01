import os
import requests
from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup

# Takip etmek istediğin tüm ürün ve bedenler
PRODUCTS = [
    {
        "url": "https://www.zara.com/tr/tr/regular-fit-triko-polo-t-shirt-p00304427.html?v1=545461878&v2=2585095",
        "sizes": ["L", "XL"],
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-kollu-bol-kesim-t-shirt-p03641837.html?v1=562548491",
        "sizes": ["S", "M"],
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-kollu-bol-kesim-t-shirt-p03641837.html?v1=562548493",
        "sizes": ["S", "M"],
    },
    {
        "url": "https://www.zara.com/tr/tr/uzun-duz-pantolon-p03641839.html?v1=562548495",
        "sizes": ["S", "M"],
    },
]

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message})

def check_stock():
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.zara.com/tr/",
    }

    for product in PRODUCTS:
        url = product["url"]
        target_sizes = product["sizes"]
        print(f"Kontrol ediliyor: {url} (Bedenler: {target_sizes})")

        try:
            response = cffi_requests.get(url, headers=headers, impersonate="chrome124", timeout=30)
            print(f"Durum kodu: {response.status_code}")

            soup = BeautifulSoup(response.text, "html.parser")
            title = soup.title.string.strip() if soup.title and soup.title.string else "Başlık yok"
            print(f"Sayfa başlığı: {title}")
            print(f"Gelen içerik (ilk 300 karakter): {response.text[:300]}")

            if response.status_code != 200 or "Access Denied" in title:
                print("Zara erişimi engelledi.")
                continue

            for target_size in target_sizes:
                found = False
                for el in soup.find_all(["button", "li", "div"]):
                    text = el.get_text(strip=True)
                    classes = " ".join(el.get("class", [])).lower()
                    if text == target_size and "out-of-stock" not in classes and "disabled" not in classes:
                        send_telegram(f"Stok geldi! Beden: {target_size}\n{url}")
                        print(f"Stok bulundu ve bildirim gönderildi: {target_size}")
                        found = True
                        break

                if not found:
                    print(f"Henüz stok yok: {target_size}")

        except Exception as e:
            print(f"Hata oluştu: {e}")

if __name__ == "__main__":
    check_stock()
