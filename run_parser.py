import requests
import csv
import re

API_KEY = "Q50U3MU0682PXVFSGQPT85HCWY2ILY3236OPSC1RVZEVDQKDGAF0Z77EAJEINXQM3UE1JVSZMJJWAVV4"  # <-- ЗАМЕНИ НА КЛЮЧ ОТ SCRAPINGBEE
SEARCH_QUERY = "Смартфоны"  # <-- СВОЙ ЗАПРОС

url = f"https://www.ozon.ru/search/?sorting=price_asc&text={SEARCH_QUERY.replace(' ', '+')}"

print(f">>> Запрашиваю: {url}")

response = requests.get(
    "https://app.scrapingbee.com/api/v1/",
    params={
        "api_key": API_KEY,
        "url": url,
        "render_js": True,
        "wait": 5000,
        "country_code": "ru"
    },
    timeout=120
)

print(f">>> Статус: {response.status_code}, размер: {len(response.text)} символов")

html = response.text

with open("debug_page.html", "w", encoding="utf-8") as f:
    f.write(html)

products = []
links = list(set(re.findall(r'href="(/product/[^"]+)"', html)))
prices = re.findall(r'(\d[\d\s]*)\s*₽', html)

print(f">>> Найдено: ссылок {len(links)}, цен {len(prices)}")

for i, link in enumerate(links[:40]):
    full_link = f"https://www.ozon.ru{link}"
    price = prices[i].replace(" ", "") if i < len(prices) else "0"
    products.append({"Название": f"Товар {i+1}", "Цена (руб)": price, "Старая цена (руб)": "", "Ссылка": full_link})

if products:
    filename = f"ozon_{SEARCH_QUERY.replace(' ', '_')}_low_price.csv"
    with open(filename, mode='w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=["Название", "Цена (руб)", "Старая цена (руб)", "Ссылка"], delimiter=';')
        writer.writeheader()
        writer.writerows(products)
    print(f">>> ГОТОВО! {len(products)} товаров → {filename}")
else:
    print(">>> Ничего не собрано")
