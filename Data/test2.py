
import requests
import csv
import re
import time

from bs4 import BeautifulSoup
from urllib.parse import (
    urljoin,
    urlparse,
    parse_qs,
    urlencode,
    urlunparse
)


# ==========================================
# 1. НАСТРОЙКИ
# ==========================================

BASE_URL = "https://maxi-retail.ru"
CITY = "arhangelsk"

CATEGORY_ID = 2907

CATEGORY_URL = (
    f"{BASE_URL}/{CITY}/catalog/{CATEGORY_ID}"
)

API_URL = (
    "https://maxi.today/api/v4/delivery-web/product/list"
)

OUTPUT_FILE = "maxi_products_test2.csv"

MAX_HTML_PAGES = 100
MAX_API_PAGES = 300

PAGE_SIZE = 24
REQUEST_DELAY = 0.5


# ==========================================
# 2. HTTP-СЕССИЯ
# ==========================================

session = requests.Session()

session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/154.0.0.0 Safari/537.36"
    )
})


# ==========================================
# 3. ПОЛУЧЕНИЕ HTML
# ==========================================

def get_soup(url):

    response = session.get(
        url,
        timeout=30
    )

    response.raise_for_status()

    return BeautifulSoup(
        response.text,
        "html.parser"
    )


# ==========================================
# 4. ФОРМИРОВАНИЕ URL HTML-СТРАНИЦЫ
# ==========================================

def get_page_url(base_url, page_number):

    parsed = urlparse(base_url)

    params = parse_qs(parsed.query)

    params["page"] = [str(page_number)]

    new_query = urlencode(
        params,
        doseq=True
    )

    return urlunparse(
        parsed._replace(query=new_query)
    )


# ==========================================
# 5. НАЗВАНИЕ ОСНОВНОЙ КАТЕГОРИИ
# ==========================================

def get_category_name(soup):

    h1 = soup.find("h1")

    if h1:
        return h1.get_text(" ", strip=True)

    return ""


# ==========================================
# 6. ПОИСК КАРТОЧЕК ТОВАРОВ
# ==========================================

def get_product_cards(soup):

    return soup.find_all(
        "div",
        class_=lambda value: (
            value and "Item_adult_wrap" in value
        )
    )


# ==========================================
# 7. ПОЛУЧЕНИЕ ID ТОВАРА ИЗ ССЫЛКИ
# ==========================================

def get_product_id(product_url):

    parsed = urlparse(product_url)

    match = re.search(
        r"/catalog/\d+/(\d+)",
        parsed.path
    )

    if match:
        return match.group(1)

    return ""


# ==========================================
# 8. ОПРЕДЕЛЕНИЕ КОЛИЧЕСТВА ТОВАРА
# ==========================================

def get_product_amount(product_name):

    name = product_name.lower().replace(",", ".")

    # Вес
    match = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(кг|килограмм(?:а|ов)?|г|гр|грамм(?:а|ов)?)\b",
        name
    )

    if match:

        amount = float(match.group(1))
        unit = match.group(2)

        if unit.startswith("кг") or unit.startswith("килограмм"):
            return amount, "кг"

        return amount, "г"

    # Объем
    match = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(мл|миллилитр(?:а|ов)?|л|литр(?:а|ов)?)\b",
        name
    )

    if match:

        amount = float(match.group(1))
        unit = match.group(2)

        if unit.startswith("л") or unit.startswith("литр"):
            return amount, "л"

        return amount, "мл"

    # Пакетики
    match = re.search(
        r"(\d+)\s*"
        r"(?:пакетик(?:а|ов)?|фильтр[- ]пакет(?:а|ов)?)",
        name
    )

    if match:
        return float(match.group(1)), "пакетик"

    # Штучные товары
    match = re.search(
        r"(\d+)\s*(?:шт\.?|штук(?:а|и)?)\b",
        name
    )

    if match:
        return float(match.group(1)), "шт"

    # Другие варианты количества
    match = re.search(
        r"(\d+)\s*"
        r"(?:диск(?:а|ов)?|капсул(?:а|ы)?|"
        r"таблет(?:ка|ки|ок)|салфет(?:ка|ки|ок))",
        name
    )

    if match:
        return float(match.group(1)), "шт"

    # Количество не указано
    return 1, "шт"


# ==========================================
# 9. РАСЧЕТ СРАВНИТЕЛЬНОЙ ЦЕНЫ
# ==========================================

def calculate_comparison_price(
    price,
    price_type,
    product_name
):

    if price == "":
        return "", ""

    unit_lower = price_type.lower()

    amount, amount_unit = get_product_amount(
        product_name
    )

    # Цена за 100 г
    if "100" in unit_lower and (
        "г" in unit_lower or "гр" in unit_lower
    ):
        return round(price, 2), "100 г"

    # Цена за 100 мл
    if "100" in unit_lower and "мл" in unit_lower:
        return round(price, 2), "100 мл"

    # Цена за кг
    if "кг" in unit_lower:
        return round(price / 10, 2), "100 г"

    # Цена за литр
    if "л" in unit_lower:
        return round(price / 10, 2), "100 мл"

    # Цена за упаковку или штуку

    if (
        "шт" in unit_lower
        or "упак" in unit_lower
        or "пак" in unit_lower
        or not unit_lower
    ):

        # Вес
        if amount_unit == "г":

            if amount > 0:
                return (
                    round(price * 100 / amount, 2),
                    "100 г"
                )

        elif amount_unit == "кг":

            grams = amount * 1000

            if grams > 0:
                return (
                    round(price * 100 / grams, 2),
                    "100 г"
                )

        # Жидкость
        elif amount_unit == "мл":

            if amount > 0:
                return (
                    round(price * 100 / amount, 2),
                    "100 мл"
                )

        elif amount_unit == "л":

            milliliters = amount * 1000

            if milliliters > 0:
                return (
                    round(price * 100 / milliliters, 2),
                    "100 мл"
                )

        # Пакетики
        elif amount_unit == "пакетик":

            if amount > 0:
                return (
                    round(price / amount, 2),
                    "1 пакетик"
                )

        # Штучные товары
        else:

            if amount > 0:
                return (
                    round(price / amount, 2),
                    "1 шт"
                )

    return round(price, 2), "1 шт"


# ==========================================
# 10. ПАРСИНГ HTML-КАРТОЧКИ
# ==========================================

def parse_product(card, category_name):

    # Ссылка на товар
    product_link = card.find(
        "a",
        class_=lambda value: (
            value and "Item_card_link" in value
        ),
        href=True
    )

    product_url = ""

    if product_link:

        product_url = urljoin(
            BASE_URL,
            product_link["href"]
        )

    product_id = get_product_id(product_url)

    # Название
    name_element = card.find(
        class_=lambda value: (
            value and "Item_card__name" in value
        )
    )

    product_name = (
        name_element.get_text(" ", strip=True)
        if name_element
        else ""
    )

    # Цена
    price_element = card.find(
        attrs={"data-testid": "price"}
    )

    price = ""

    if price_element:

        price_text = price_element.get_text(
            " ",
            strip=True
        )

        price_match = re.search(
            r"\d+[.,]?\d*",
            price_text.replace(" ", "")
        )

        if price_match:

            price = float(
                price_match.group().replace(",", ".")
            )

    # Тип цены
    unit_element = card.find(
        attrs={"data-testid": "unit"}
    )

    price_type = (
        unit_element.get_text(" ", strip=True)
        if unit_element
        else ""
    )

    # Количество
    amount, amount_unit = get_product_amount(
        product_name
    )

    # Цена для сравнения
    price_per_unit, comparison_unit = (
        calculate_comparison_price(
            price,
            price_type,
            product_name
        )
    )

    # Изображение из HTML — резервный вариант
    image_element = card.find("img")

    image_url = ""

    if image_element:

        image_src = (
            image_element.get("src")
            or image_element.get("data-src")
        )

        if image_src:

            image_url = urljoin(
                BASE_URL,
                image_src
            )

    return {
        "product_id": product_id,
        "product_url": product_url,
        "product": product_name,
        "category": category_name,
        "subcategory": "",
        "category_id": "",
        "price": price,
        "price_type": price_type,
        "quantity": amount,
        "quantity_unit": amount_unit,
        "price_per_unit": price_per_unit,
        "comparison_unit": comparison_unit,
        "image": image_url
    }


# ==========================================
# 11. ПОЛУЧЕНИЕ ДАННЫХ ИЗ API
# ==========================================

def get_api_products():

    print("\n========== ЗАГРУЗКА API ==========")

    api_products = {}

    api_headers = {
        "Accept": "application/json",
        "Origin": "https://maxi-retail.ru",
        "Referer": "https://maxi-retail.ru/",
        "applicationversion": "26.21.1",
        "citycode": CITY,
        "platformname": "WEB"
    }

    for page_number in range(
        1,
        MAX_API_PAGES + 1
    ):

        params = {
            "filter_offer": "false",
            "sort": "POPULAR",
            "page_number": page_number,
            "page_size": PAGE_SIZE,
            "city_code": CITY,
            "q": "",
            "category_id": CATEGORY_ID
        }

        print(
            f"API: загружаем страницу {page_number}"
        )

        try:

            response = session.get(
                API_URL,
                params=params,
                headers=api_headers,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

        except Exception as error:

            print("Ошибка API:", error)
            break

        products = data.get("response")

        # Проверяем ответ API
        if not isinstance(products, list):

            print(
                "API вернул ошибку:",
                data.get("errorMessage", "Неизвестная ошибка")
            )

            break

        # Если товаров нет — страницы закончились
        if not products:

            print("API: товары закончились.")
            break

        new_products = 0

        for item in products:

            product_id = str(item.get("id", ""))

            if not product_id:
                continue

            api_products[product_id] = item

            new_products += 1

        print("Получено товаров:", len(products))
        print("Всего в API:", len(api_products))

        # Если новых товаров нет — прекращаем
        if new_products == 0:
            break

        time.sleep(REQUEST_DELAY)

    print(
        "\nВсего товаров получено из API:",
        len(api_products)
    )

    return api_products


# ==========================================
# 12. АВТОМАТИЧЕСКОЕ ОПРЕДЕЛЕНИЕ КАТЕГОРИЙ
# ==========================================

category_cache = {}


def get_subcategory_name(category_id):

    category_id = str(category_id)

    # Если категорию уже находили — берем из кэша
    if category_id in category_cache:
        return category_cache[category_id]

    category_url = (
        f"{BASE_URL}/{CITY}/catalog/{category_id}"
    )

    print(
        f"Определяем категорию ID {category_id}..."
    )

    try:

        soup = get_soup(category_url)

        # Название категории обычно находится в h1
        h1 = soup.find("h1")

        if h1:

            category_name = h1.get_text(
                " ",
                strip=True
            )

        else:
            category_name = ""

        # Если h1 не найден, пробуем title
        if not category_name:

            title = soup.find("title")

            if title:
                category_name = title.get_text(
                    " ",
                    strip=True
                )

        if not category_name:

            category_name = (
                f"Категория {category_id}"
            )

    except Exception as error:

        print(
            f"Не удалось получить категорию "
            f"{category_id}:",
            error
        )

        category_name = (
            f"Категория {category_id}"
        )

    # Сохраняем в кэш
    category_cache[category_id] = category_name

    time.sleep(REQUEST_DELAY)

    return category_name


# ==========================================
# 13. СБОР ТОВАРОВ ИЗ HTML
# ==========================================

print("\n========== СБОР HTML ==========")

results = []
seen_products = set()

category_name = ""

for page_number in range(
    1,
    MAX_HTML_PAGES + 1
):

    page_url = get_page_url(
        CATEGORY_URL,
        page_number
    )

    print(
        f"\nHTML: загружаем страницу {page_number}"
    )

    try:

        soup = get_soup(page_url)

    except requests.RequestException as error:

        print("Ошибка загрузки HTML:", error)
        break

    if not category_name:

        category_name = get_category_name(soup)

        print(
            "Основная категория:",
            category_name
        )

    product_cards = get_product_cards(soup)

    print(
        "Найдено карточек:",
        len(product_cards)
    )

    if not product_cards:

        print("HTML: товары закончились.")
        break

    new_products = 0

    for card in product_cards:

        try:

            product_data = parse_product(
                card,
                category_name
            )

            product_id = product_data["product_id"]

            if not product_id:
                continue

            if product_id in seen_products:
                continue

            seen_products.add(product_id)

            results.append(product_data)

            new_products += 1

        except Exception as error:

            print(
                "Ошибка обработки карточки:",
                error
            )

    print("Новых товаров:", new_products)
    print("Всего собрано:", len(results))

    if new_products == 0:

        print(
            "Новых товаров нет. "
            "Останавливаем сбор HTML."
        )

        break

    time.sleep(REQUEST_DELAY)


# ==========================================
# 14. ОБОГАЩЕНИЕ HTML-ДАННЫХ ЧЕРЕЗ API
# ==========================================

api_products = get_api_products()

print("\n========== ОБОГАЩЕНИЕ ДАННЫХ ==========")

matched_products = 0
images_updated = 0
categories_updated = 0

for product in results:

    product_id = str(product["product_id"])

    api_item = api_products.get(product_id)

    if not api_item:
        continue

    matched_products += 1

    # --------------------------------------
    # Изображение из API
    # --------------------------------------

    api_image = api_item.get("image_url")

    if api_image:

        product["image"] = api_image

        images_updated += 1

    # --------------------------------------
    # ID подробной категории
    # --------------------------------------

    api_category_id = api_item.get("category_id")

    if api_category_id is not None:

        product["category_id"] = str(
            api_category_id
        )

        # Автоматически определяем название категории
        subcategory_name = get_subcategory_name(
            api_category_id
        )

        product["subcategory"] = subcategory_name

        categories_updated += 1


print("\nСовпало товаров HTML + API:", matched_products)
print("Обновлено изображений:", images_updated)
print("Определено категорий:", categories_updated)


# ==========================================
# 15. СОХРАНЕНИЕ CSV
# ==========================================

fieldnames = [
    "product",
    "category",
    "subcategory",
    "category_id",
    "price",
    "price_type",
    "quantity",
    "quantity_unit",
    "price_per_unit",
    "comparison_unit",
    "image"
]

with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for product in results:

        row = {
            key: product.get(key, "")
            for key in fieldnames
        }

        writer.writerow(row)


# ==========================================
# 16. ИТОГИ
# ==========================================

print("\n========== ГОТОВО ==========")

print("Основная категория:", category_name)
print("Товаров из HTML:", len(results))
print("Товаров из API:", len(api_products))
print("Совпадений:", matched_products)
print("Файл:", OUTPUT_FILE)
