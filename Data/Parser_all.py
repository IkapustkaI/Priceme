
import requests
import csv
import re
import time

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse


# ==========================================
# 1. НАСТРОЙКИ
# ==========================================

BASE_URL = "https://maxi-retail.ru"
CATEGORY_ID = 2907

CATEGORY_URL = (
    f"{BASE_URL}/arhangelsk/catalog/{CATEGORY_ID}"
)

OUTPUT_FILE = "maxi_products_test.csv"

# Максимальное количество страниц
MAX_PAGES = 100

# Пауза между запросами
REQUEST_DELAY = 0.5

session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0"
})


# ==========================================
# 2. ПОЛУЧЕНИЕ HTML
# ==========================================

def get_soup(url):
    response = session.get(url, timeout=20)
    response.raise_for_status()

    return BeautifulSoup(
        response.text,
        "html.parser"
    )


# ==========================================
# 3. ФОРМИРОВАНИЕ URL СТРАНИЦЫ
# ==========================================

def get_page_url(base_url, page_number):

    parsed = urlparse(base_url)
    params = parse_qs(parsed.query)

    params["page"] = [str(page_number)]

    new_query = urlencode(params, doseq=True)

    return urlunparse(
        parsed._replace(query=new_query)
    )


# ==========================================
# 4. НАЗВАНИЕ КАТЕГОРИИ
# ==========================================

def get_category_name(soup):

    category_link = soup.find(
        "a",
        class_=lambda value: (
            value and "categories_link" in value
        )
    )

    if category_link:
        return category_link.get_text(" ", strip=True)

    h1 = soup.find("h1")

    if h1:
        return h1.get_text(" ", strip=True)

    return ""


# ==========================================
# 5. ПОИСК КАРТОЧЕК ТОВАРОВ
# ==========================================

def get_product_cards(soup):

    return soup.find_all(
        "div",
        class_=lambda value: (
            value and "Item_adult_wrap" in value
        )
    )


# ==========================================
# 6. ОПРЕДЕЛЕНИЕ КОЛИЧЕСТВА И ЕДИНИЦЫ
# ==========================================

def get_product_amount(product_name):

    name = product_name.lower().replace(",", ".")

    # --------------------------------------
    # Вес: кг, г
    # --------------------------------------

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

    # --------------------------------------
    # Объем: мл, л
    # --------------------------------------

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

    # --------------------------------------
    # Пакетики
    # --------------------------------------

    match = re.search(
        r"(\d+)\s*"
        r"(?:пакетик(?:а|ов)?|фильтр[- ]пакет(?:а|ов)?)",
        name
    )

    if match:
        return float(match.group(1)), "пакетик"

    # --------------------------------------
    # Штучные товары
    # --------------------------------------

    match = re.search(
        r"(\d+)\s*(?:шт\.?|штук(?:а|и)?)\b",
        name
    )

    if match:
        return float(match.group(1)), "шт"

    # --------------------------------------
    # Другие варианты количества
    # --------------------------------------

    match = re.search(
        r"(\d+)\s*"
        r"(?:диск(?:а|ов)?|капсул(?:а|ы)?|"
        r"таблет(?:ка|ки|ок)|салфет(?:ка|ки|ок))",
        name
    )

    if match:
        return float(match.group(1)), "шт"

    # --------------------------------------
    # Если количество не указано
    # --------------------------------------

    return 1, "шт"


# ==========================================
# 7. РАСЧЕТ ЦЕНЫ ДЛЯ СРАВНЕНИЯ
# ==========================================

def calculate_comparison_price(price, price_type, product_name):

    if price == "":
        return "", ""

    unit_lower = price_type.lower()

    amount, amount_unit = get_product_amount(product_name)

    # --------------------------------------
    # Цена уже за 100 грамм
    # --------------------------------------

    if "100" in unit_lower and (
        "г" in unit_lower or "гр" in unit_lower
    ):
        return round(price, 2), "100 г"

    # --------------------------------------
    # Цена уже за 100 мл
    # --------------------------------------

    if "100" in unit_lower and "мл" in unit_lower:
        return round(price, 2), "100 мл"

    # --------------------------------------
    # Цена за килограмм
    # --------------------------------------

    if "кг" in unit_lower:
        return round(price / 10, 2), "100 г"

    # --------------------------------------
    # Цена за литр
    # --------------------------------------

    if "л" in unit_lower:
        return round(price / 10, 2), "100 мл"

    # --------------------------------------
    # Цена за упаковку / штуку
    # --------------------------------------

    if (
        "шт" in unit_lower
        or "упак" in unit_lower
        or "пак" in unit_lower
        or not unit_lower
    ):

        # Весовой товар
        if amount_unit == "г":

            if amount > 0:
                return round(price * 100 / amount, 2), "100 г"

        elif amount_unit == "кг":

            grams = amount * 1000

            if grams > 0:
                return round(price * 100 / grams, 2), "100 г"

        # Жидкость
        elif amount_unit == "мл":

            if amount > 0:
                return round(price * 100 / amount, 2), "100 мл"

        elif amount_unit == "л":

            milliliters = amount * 1000

            if milliliters > 0:
                return round(
                    price * 100 / milliliters,
                    2
                ), "100 мл"

        # Пакетированный товар
        elif amount_unit == "пакетик":

            if amount > 0:
                return round(price / amount, 2), "1 пакетик"

        # Штучный товар
        else:

            if amount > 0:
                return round(price / amount, 2), "1 шт"

    # --------------------------------------
    # Если тип цены не удалось определить
    # --------------------------------------

    return round(price, 2), "1 шт"


# ==========================================
# 8. ИЗВЛЕЧЕНИЕ ДАННЫХ ТОВАРА
# ==========================================

def parse_product(card, category_name):

    # --------------------------------------
    # Ссылка на товар
    # --------------------------------------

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

    # --------------------------------------
    # Название
    # --------------------------------------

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

    # --------------------------------------
    # Цена
    # --------------------------------------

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

    # --------------------------------------
    # Тип цены
    # --------------------------------------

    unit_element = card.find(
        attrs={"data-testid": "unit"}
    )

    price_type = (
        unit_element.get_text(" ", strip=True)
        if unit_element
        else ""
    )

    # --------------------------------------
    # Количество и единица товара
    # --------------------------------------

    amount, amount_unit = get_product_amount(
        product_name
    )

    if amount_unit == "г":
        quantity = amount
        quantity_unit = "г"

    elif amount_unit == "кг":
        quantity = amount
        quantity_unit = "кг"

    elif amount_unit == "мл":
        quantity = amount
        quantity_unit = "мл"

    elif amount_unit == "л":
        quantity = amount
        quantity_unit = "л"

    elif amount_unit == "пакетик":
        quantity = amount
        quantity_unit = "пакетиков"

    else:
        quantity = amount
        quantity_unit = "шт"

    # --------------------------------------
    # Цена для сравнения
    # --------------------------------------

    price_per_unit, comparison_unit = (
        calculate_comparison_price(
            price,
            price_type,
            product_name
        )
    )

    # --------------------------------------
    # Изображение
    # --------------------------------------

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
        "product_url": product_url,
        "product": product_name,
        "category": category_name,
        "price": price,
        "price_type": price_type,
        "quantity": quantity,
        "quantity_unit": quantity_unit,
        "price_per_unit": price_per_unit,
        "comparison_unit": comparison_unit,
        "image": image_url
    }


# ==========================================
# 9. СБОР ТОВАРОВ СО ВСЕХ СТРАНИЦ
# ==========================================

results = []
seen_products = set()

category_name = ""

for page_number in range(1, MAX_PAGES + 1):

    page_url = get_page_url(
        CATEGORY_URL,
        page_number
    )

    print(f"\nЗагружаем страницу {page_number}...")
    print(page_url)

    try:

        soup = get_soup(page_url)

    except requests.RequestException as error:

        print("Ошибка загрузки страницы:", error)
        break

    # Название категории
    if not category_name:

        category_name = get_category_name(soup)

        print("Категория:", category_name)

    # Карточки товаров
    product_cards = get_product_cards(soup)

    print("Найдено карточек:", len(product_cards))

    # Если карточек нет, страницы закончились
    if not product_cards:

        print("Товары закончились.")
        break

    new_products = 0

    for card in product_cards:

        try:

            product_data = parse_product(
                card,
                category_name
            )

            product_url = product_data["product_url"]

            # Пропускаем карточки без ссылки
            if not product_url:
                continue

            # Удаляем дубликаты
            if product_url in seen_products:
                continue

            seen_products.add(product_url)
            results.append(product_data)

            new_products += 1

        except Exception as error:

            print(
                "Ошибка обработки карточки:",
                error
            )

    print("Новых товаров:", new_products)
    print("Всего собрано:", len(results))

    # Если новых товаров нет, останавливаемся
    if new_products == 0:

        print("Новых товаров нет. Останавливаем сбор.")
        break

    time.sleep(REQUEST_DELAY)


# ==========================================
# 10. СОХРАНЕНИЕ CSV
# ==========================================

fieldnames = [
    "product",
    "category",
    "price",
    "price_type",
    "quantity",
    "quantity_unit",
    "price_per_unit",
    "comparison_unit",
    "image"
]

csv_results = []

for product in results:

    csv_results.append({
        key: product.get(key, "")
        for key in fieldnames
    })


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
    writer.writerows(csv_results)


# ==========================================
# 11. ИТОГИ
# ==========================================

print("\n========== ГОТОВО ==========")

print("Категория:", category_name)
print("Товаров записано:", len(results))
print("Файл:", OUTPUT_FILE)
