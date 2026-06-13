import requests
import csv
import json

SEARCH_QUERY = "Смартфоны"  # <-- СВОЙ ЗАПРОС

print(f">>> Ищу через API Ozon: {SEARCH_QUERY}")

# Используем мобильное API Ozon
url = "https://www.ozon.ru/api/entrypoint-api.bx/page/json/v2?url=/search/"

headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

params = {
    "sorting": "price_asc",
    "text": SEARCH_QUERY,
    "page": 1,
    "layout_container": "categorySearchMegapagination",
    "layout_page_index": 1
}

try:
    response = requests.get(url, headers=headers, params=params, timeout=30)
    print(f">>> Статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        
        # Сохраняем полный ответ для отладки
        with open("api_response.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(">>> JSON ответ сохранён в api_response.json")
        
        # Пробуем найти товары в ответе
        products = []
        
        # Ищем товары в разных возможных местах ответа
        items = []
        
        # Вариант 1: widgets
        if "widgets" in data:
            for widget in data["widgets"]:
                if "items" in widget:
                    items.extend(widget["items"])
        
        # Вариант 2: layout
        if not items and "layout" in data:
            for section in data.get("layout", []):
                if "items" in section:
                    items.extend(section["items"])
        
        # Вариант 3: trackingPayloads
        if not items and "trackingPayloads" in data:
            for payload in data["trackingPayloads"]:
                if "items" in payload:
                    items.extend(payload["items"])
        
        print(f">>> Найдено товаров: {len(items)}")
        
        for item in items[:50]:  # Берём до 50 товаров
            try:
                # Пробуем разные поля
                name = item.get("title") or item.get("name") or "Нет названия"
                
                # Цена
                price = ""
                if "price" in item:
                    price = str(item["price"]).replace(" ", "")
                elif "finalPrice" in item:
                    price = str(item["finalPrice"]).replace(" ", "")
                elif "mainPrice" in item:
                    price = str(item["mainPrice"]).replace(" ", "")
                
                # Старая цена
                old_price = ""
                if "originalPrice" in item:
                    old_price = str(item["originalPrice"]).replace(" ", "")
                elif "oldPrice" in item:
                    old_price = str(item["oldPrice"]).replace(" ", "")
                
                # Ссылка
                link = ""
                if "link" in item:
                    link = item["link"]
                elif "url" in item:
                    link = item["url"]
                elif "id" in item:
                    link = f"https://www.ozon.ru/product/{item['id']}"
                
                if price:  # Добавляем только если есть цена
                    products.append({
                        "Название": name[:150],
                        "Цена (руб)": price.replace(",", "."),
                        "Старая цена (руб)": old_price.replace(",", ".") if old_price else "",
                        "Ссылка": link
                    })
                    
            except Exception as e:
                print(f"Ошибка в товаре: {e}")
                continue
        
        if products:
            filename = f"ozon_{SEARCH_QUERY.replace(' ', '_')}_low_price.csv"
            with open(filename, mode='w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=["Название", "Цена (руб)", "Старая цена (руб)", "Ссылка"], delimiter=';')
                writer.writeheader()
                writer.writerows(products)
            print(f">>> ГОТОВО! {len(products)} товаров → {filename}")
        else:
            print(">>> Товары не найдены в JSON. Проверь api_response.json")
            print(f">>> Ключи в ответе: {list(data.keys())[:10]}")
    else:
        print(f">>> Ошибка API: {response.status_code}")
        print(f">>> Ответ: {response.text[:500]}")
        
except Exception as e:
    print(f">>> Ошибка: {e}")
