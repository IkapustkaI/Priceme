# -*- coding: utf-8 -*-
"""
Парсер каталога магазина «Магнит» для конкретной точки.

Целевой магазин:
    г. Архангельск, ул. Урицкого, д. 50 к. 1
    (код магазина в API Магнита — 080052, находится автоматически по адресу)

Данные берутся из публичного API сайта https://magnit.ru:
  - /webgate/v1/stores-facade/search/detail — поиск магазина по адресу
  - /webgate/v1/stores-facade/store         — карточка магазина (проверка адреса)
  - /webgate/v3/categories/store/{code}     — дерево категорий магазина
  - /webgate/v2/goods/search                — товары категории для магазина

По умолчанию используется режим "В магазине" (offline-каталог и цены
конкретной торговой точки): storetype=1, catalogtype=1.
Дополнительно поддерживаются режимы доставки и самовывоза.

Результат сохраняется в CSV с колонками Макси + product_id:
    product, category, subcategory, category_id, price, price_type,
    quantity, quantity_unit, price_per_unit, comparison_unit, image,
    product_id

Запуск:
    py parse_magnit.py
    py parse_magnit.py --output magnit_products_uritskogo50.csv
    py parse_magnit.py --cache-dir .magnit_cache --workers 4
    py parse_magnit.py --mode pickup

Требуется только стандартный requests (как и для parse_all_maxi.py).
"""

import argparse
import csv
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests


# ==========================================
# 1. НАСТРОЙКИ
# ==========================================

WEBGATE_BASE = "https://magnit.ru/webgate"

STORES_SEARCH_URL = f"{WEBGATE_BASE}/v1/stores-facade/search/detail"
STORE_DETAIL_URL = f"{WEBGATE_BASE}/v1/stores-facade/store"
CATEGORIES_URL = f"{WEBGATE_BASE}/v3/categories/store/{{store_code}}"
GOODS_SEARCH_URL = f"{WEBGATE_BASE}/v2/goods/search"

SITE_URL = "https://magnit.ru"
SITE_REFERER = "https://magnit.ru/categories"

# Искомый магазин. Координаты используются только для выбора из нескольких
# совпадений по адресу и для проверки, что найден именно нужный магазин.
TARGET_STORE = {
    "query": "Урицкого 50",
    "city": "архангельск",
    "street": "урицкого",
    "house": "50",
    "building": "1",
    "latitude": 64.535727,
    "longitude": 40.56664,
}

# Режимы каталога Магнита.
# catalogType: 1 — «В магазине» (offline), 2 — «Доставка», 3 — «Самовывоз».
# Для магазина формата MM сервис доставки/самовывоза называется express,
# а offline-каталог запрашивается с legacy storetype=1.
MODES = {
    "offline": {
        "title": "В магазине",
        "store_type": "1",
        "catalog_type": "1",
    },
    "delivery": {
        "title": "Доставка",
        "store_type": "express",
        "catalog_type": "2",
    },
    "pickup": {
        "title": "Самовывоз",
        "store_type": "express",
        "catalog_type": "3",
    },
}

PAGE_SIZE = 33  # максимум, который принимает /v2/goods/search
REQUEST_TIMEOUT = 30
DEFAULT_WORKERS = 4
PAGE_DELAY = 0.08  # небольшая пауза между страницами одной категории

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/154.0.0.0 Safari/537.36"
)

API_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    "Origin": SITE_URL,
    "Referer": SITE_REFERER,
    "User-Agent": USER_AGENT,
}

FIELDNAMES = [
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
    "image",
    "product_id",
]

# Верхнеуровневые разделы-подборки на /categories, которые дублируют товары
# обычных отделов (акции, сезонные коллекции, промокоды). Они не исключаются
# из обхода, но при выборе раздела для товара имеют меньший приоритет.
PROMO_ROOT_IDS = {
    119568,  # Затеваем праздник
    107677,  # Только у нас
    100230,  # Стоит попробовать
    58701,   # Промокод МАГНИТ
    53451,   # Акции каждый день (есть в доставке/самовывозе)
    48465,   # Полка находок
    118210,  # Питание в балансе
    48463,   # Что ещё интересного
}

# Тематические листья-коллекции внутри обычных отделов, которые тоже
# дублируют товары основных подкатегорий (например, «Наши бренды»).
CURATED_LEAF_NAMES = {
    "наши бренды",
    "новый год со вкусом",
    "любимые десерты",
    "вкусные каникулы",
    "любимое от темы",
    "сырная классика",
    "для сладкого стола",
    "топ под настроение",
    "сырки от матроскина",
    "праздники с улыбкой",
    "любимые блюда",
    "полетели отмечать",
    "хиты от папа может",
    "готовьте, что любите",
    "новый год с фишкой",
    "подарить на новый год",
    "любимый аромат",
    "традиционно вкусно",
    "пусть будет здорово",
    "бодрящие скидки",
    "майонез для любимых блюд",
    "коньяк крыма",
    "источники архыза",
}

_thread_local = threading.local()


def get_session():
    """Отдельная requests.Session на каждый поток."""
    if not hasattr(_thread_local, "session"):
        session = requests.Session()
        session.headers.update(API_HEADERS)
        _thread_local.session = session
    return _thread_local.session


def api_request(method, url, params=None, json_body=None, tries=10):
    """Запрос к API Магнита с ретраями и экспоненциальной паузой."""
    last_error = None
    for attempt in range(tries):
        retry = False
        try:
            response = get_session().request(
                method,
                url,
                params=params,
                json=json_body,
                timeout=REQUEST_TIMEOUT,
            )
            if response.status_code == 200:
                try:
                    return response.json()
                except ValueError as error:
                    last_error = f"некорректный JSON: {error}"
                    retry = True
            elif response.status_code == 429 or response.status_code >= 500:
                last_error = (
                    f"HTTP {response.status_code}: "
                    f"{response.text[:300]}"
                )
                retry = True
            else:
                raise RuntimeError(
                    f"API вернул HTTP {response.status_code} для {url}: "
                    f"{response.text[:500]}"
                )
        except RuntimeError:
            raise
        except Exception as error:  # сеть, таймаут, JSON и т.п.
            last_error = repr(error)
            retry = True

        if not retry or attempt == tries - 1:
            break

        delay = min(0.6 * (2 ** attempt), 20)
        time.sleep(delay + random.random() * 0.4)

    raise RuntimeError(f"Не удалось выполнить {method} {url}: {last_error}")


# ==========================================
# 2. ПОИСК НУЖНОГО МАГАЗИНА
# ==========================================

def normalize_text(value):
    return (value or "").lower().replace("ё", "е")


def address_matches_target(address):
    """Проверяет, что адрес относится к Архангельску, ул. Урицкого, д. 50 к. 1."""
    text = normalize_text(address)
    if TARGET_STORE["city"] not in text:
        return False
    if TARGET_STORE["street"] not in text:
        return False

    house_pattern = rf"\bд\.?\s*{TARGET_STORE['house']}\b"
    building_pattern = (
        rf"\b(?:к|корп)\.?\s*{TARGET_STORE['building']}\b"
    )
    return bool(
        re.search(house_pattern, text)
        and re.search(building_pattern, text)
    )


def distance_squared(lat1, lon1, lat2, lon2):
    return (lat1 - lat2) ** 2 + (lon1 - lon2) ** 2


def fetch_store_details(store_code):
    return api_request(
        "POST",
        STORE_DETAIL_URL,
        json_body={
            "externalId": {
                "owner": "OWNER_MAGNIT",
                "storeCode": str(store_code),
            }
        },
    )


def resolve_target_store(store_code=None):
    """
    Находит магазин по адресу и возвращает его карточку из API.

    В выдаче поиска по «Урицкого 50» есть два магазина (Архангельск и
    Ярославль), поэтому результат обязательно фильтруется по адресу.
    """
    if store_code:
        details = fetch_store_details(store_code)
        address = details.get("address", "")
        if not address_matches_target(address):
            raise RuntimeError(
                f"Магазин {store_code} имеет адрес «{address}», "
                "что не совпадает с целевым адресом "
                "(г. Архангельск, ул. Урицкого, д. 50 к. 1)."
            )
        return details

    payload = {
        "filters": {
            "query": TARGET_STORE["query"],
            "deliveryTypeList": ["DELIVERY_TYPE_PICKUP"],
            "storeTypeListV2": [
                "MM",
                "GM",
                "DARKSTORE",
                "ME",
                "MC",
                "MM_MINI",
                "ZARYAD",
            ],
        },
        "pagination": {"offset": 0, "size": 50},
        "sorting": {
            "sortBy": "SORT_BY_CITY",
            "sortType": "SORT_TYPE_ASC",
        },
    }
    data = api_request("POST", STORES_SEARCH_URL, json_body=payload)
    candidates = data.get("data") or []

    matched = [
        item for item in candidates
        if address_matches_target(item.get("address", ""))
    ]
    if not matched:
        addresses = "; ".join(
            str(item.get("address", "")) for item in candidates
        )
        raise RuntimeError(
            "Не удалось найти магазин по адресу "
            "г. Архангельск, ул. Урицкого, д. 50 к. 1. "
            f"Найдено в поиске: {addresses or 'ничего'}"
        )

    def sort_key(item):
        coords = item.get("coordinates") or {}
        try:
            lat = float(coords.get("latitude"))
            lon = float(coords.get("longitude"))
        except (TypeError, ValueError):
            return (1, 0.0)
        dist = distance_squared(
            lat,
            lon,
            TARGET_STORE["latitude"],
            TARGET_STORE["longitude"],
        )
        return (0, dist)

    matched.sort(key=sort_key)
    best = matched[0]
    code = (best.get("externalId") or {}).get("storeCode")
    if not code:
        raise RuntimeError("В ответе API у найденного магазина нет storeCode")

    # Дополнительно проверяем карточку магазина.
    details = fetch_store_details(code)
    if not address_matches_target(details.get("address", "")):
        raise RuntimeError(
            f"Карточка магазина {code} вернула неожиданный адрес: "
            f"{details.get('address')}"
        )
    return details


# ==========================================
# 3. ДЕРЕВО КАТЕГОРИЙ
# ==========================================

def fetch_category_tree(store_code, mode):
    url = CATEGORIES_URL.format(store_code=store_code)
    data = api_request(
        "GET",
        url,
        params={
            "storetype": mode["store_type"],
            "catalogtype": mode["catalog_type"],
        },
    )
    return data.get("items") or []


def collect_leaves(tree_nodes):
    """
    Возвращает все листовые категории дерева в порядке обхода.

    У каждого листа сохраняется путь и корневой раздел: именно корневой
    раздел идёт в колонку category, а сам лист — в subcategory/category_id.
    """
    leaves = []
    counter = {"order": 0}

    def walk(node, path, parent):
        children = node.get("children") or []
        if not children:
            root = path[0] if path else node
            root_id = root.get("id")
            name = (node.get("name") or "").strip()
            leaf = {
                "id": node.get("id"),
                "name": name,
                "seo_code": node.get("seoCode") or "",
                "root_id": root_id,
                "root_name": (root.get("name") or "").strip(),
                "group_id": parent.get("id") if parent else root_id,
                "group_name": (
                    (parent.get("name") or "").strip()
                    if parent
                    else (root.get("name") or "").strip()
                ),
                "path": [
                    (item.get("name") or "").strip() for item in path
                ] + [name],
                "order": counter["order"],
            }
            counter["order"] += 1
            leaves.append(leaf)
            return

        for child in children:
            walk(child, path + [node], node)

    for root in tree_nodes:
        walk(root, [], None)

    return leaves


def leaf_priority(leaf):
    """
    Приоритет листа при выборе категории для товара, который встречается
    сразу в нескольких листьях.

    1) обычные отделы важнее промо-разделов;
    2) обычные подкатегории важнее тематических коллекций («Наши бренды» и т.п.);
    3) при равенстве — порядок в дереве категорий.
    """
    is_promo_root = 1 if leaf["root_id"] in PROMO_ROOT_IDS else 0
    is_curated = (
        1
        if normalize_text(leaf["name"]) in CURATED_LEAF_NAMES
        else 0
    )
    return (is_promo_root, is_curated, leaf["order"])


# ==========================================
# 4. ЗАГРУЗКА ТОВАРОВ КАТЕГОРИЙ
# ==========================================

def cache_file_path(cache_dir, store_code, mode_name, leaf_id):
    if not cache_dir:
        return None
    return (
        Path(cache_dir)
        / f"{store_code}_{mode_name}"
        / f"leaf_{leaf_id}.json"
    )


def load_leaf_cache(cache_dir, store_code, mode_name, leaf_id):
    path = cache_file_path(cache_dir, store_code, mode_name, leaf_id)
    if not path or not path.exists():
        return None
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        if (
            data.get("complete")
            and str(data.get("id")) == str(leaf_id)
            and isinstance(data.get("items"), list)
        ):
            return data["items"]
    except Exception:
        pass
    return None


def save_leaf_cache(
    cache_dir, store_code, mode_name, leaf_id, items, pages
):
    path = cache_file_path(cache_dir, store_code, mode_name, leaf_id)
    if not path:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = str(path) + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(
            {
                "id": leaf_id,
                "complete": True,
                "pages": pages,
                "items": items,
            },
            file,
            ensure_ascii=False,
        )
    os.replace(temp_path, path)


def fetch_leaf_products(
    leaf_id,
    store_code,
    mode_name,
    mode,
    cache_dir=None,
):
    """Загружает все товары одного листа категории для магазина."""
    cached = load_leaf_cache(
        cache_dir, store_code, mode_name, leaf_id
    )
    if cached is not None:
        return cached

    items = []
    seen = set()
    offset = 0
    pages = 0

    while True:
        body = {
            "categories": [leaf_id],
            "includeAdultGoods": True,
            "pagination": {"limit": PAGE_SIZE, "offset": offset},
            "sort": {"order": "desc", "type": "popularity"},
            "storeCode": str(store_code),
            "storeType": mode["store_type"],
            "catalogType": mode["catalog_type"],
        }
        data = api_request(
            "POST", GOODS_SEARCH_URL, json_body=body
        )
        page_items = data.get("items") or []
        pages += 1

        if not page_items:
            break

        new_count = 0
        for item in page_items:
            product_id = str(
                item.get("id") or item.get("productId") or ""
            )
            if not product_id or product_id in seen:
                continue
            seen.add(product_id)
            new_count += 1
            items.append(item)

        pagination = data.get("pagination") or {}
        has_more = pagination.get("hasMore")
        next_offset = pagination.get("nextOffset")
        if (
            not has_more
            or new_count == 0
            or not isinstance(next_offset, int)
            or next_offset <= offset
        ):
            break

        offset = next_offset
        if pages > 1000:
            break
        if PAGE_DELAY:
            time.sleep(PAGE_DELAY)

    save_leaf_cache(
        cache_dir, store_code, mode_name, leaf_id, items, pages
    )
    return items


def crawl_all_leaves(
    leaves,
    store_code,
    mode_name,
    mode,
    cache_dir=None,
    workers=DEFAULT_WORKERS,
):
    """Обходит все листья дерева категорий и возвращает товары по листам."""
    leaf_items = {}
    errors = []
    started = time.time()
    processed = 0
    total_entries = 0
    total_leaves = len(leaves)

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(
                fetch_leaf_products,
                leaf["id"],
                store_code,
                mode_name,
                mode,
                cache_dir,
            ): leaf
            for leaf in leaves
        }
        for future in as_completed(futures):
            leaf = futures[future]
            try:
                items = future.result()
            except Exception as error:
                print(
                    f"Ошибка категории {leaf['id']} "
                    f"({leaf['root_name']} > {leaf['name']}): {error}",
                    flush=True,
                )
                errors.append((leaf["id"], str(error)))
                items = []
            leaf_items[leaf["id"]] = items
            total_entries += len(items)
            processed += 1

            if (
                processed % 25 == 0
                or processed == total_leaves
            ):
                print(
                    f"Категорий обработано: {processed}/{total_leaves}, "
                    f"позиций: {total_entries}, "
                    f"{time.time() - started:.0f} с",
                    flush=True,
                )

    print(
        f"Готово: листьев {len(leaf_items)}, "
        f"позиций в категориях {total_entries}, "
        f"ошибок {len(errors)}",
        flush=True,
    )
    return leaf_items, errors


# ==========================================
# 5. РАСЧЁТ КОЛИЧЕСТВА И ЦЕНЫ ЗА ЕДИНИЦУ
# ==========================================

def get_product_amount(text):
    """
    Вытаскивает количество/вес/объём из названия или метки товара.
    Возвращает (количество, единица).
    """
    name = normalize_text(text).replace("\u00a0", " ")
    name = re.sub(r"(\d),(\d)", r"\1.\2", name)

    # Вес
    match = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(кг|килограмм(?:а|ов)?|г|гр|грамм(?:а|ов)?)\b",
        name,
    )
    if match:
        amount = float(match.group(1))
        unit = match.group(2)
        if unit.startswith("кг") or unit.startswith("килограмм"):
            return amount, "кг"
        return amount, "г"

    # Объём
    match = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(мл|миллилитр(?:а|ов)?|л|литр(?:а|ов)?)\b",
        name,
    )
    if match:
        amount = float(match.group(1))
        unit = match.group(2)
        if unit.startswith("л") or unit.startswith("литр"):
            return amount, "л"
        return amount, "мл"

    # Пакетики (в названиях Магнита чай часто указан как «25пак»)
    match = re.search(
        r"(\d+)\s*"
        r"(?:пакетик\w*|фильтр[- ]пакет\w*|пак\b)",
        name,
    )
    if match:
        return float(match.group(1)), "пакетик"

    # Штучные товары
    match = re.search(
        r"(\d+)\s*(?:шт\.?|штук(?:а|и)?)\b",
        name,
    )
    if match:
        return float(match.group(1)), "шт"

    # Другие варианты поштучного количества
    match = re.search(
        r"(\d+)\s*"
        r"(?:диск(?:а|ов)?|капсул(?:а|ы)?|"
        r"таблет(?:ка|ки|ок)|салфет(?:ка|ки|ок)|"
        r"рулон(?:а|ов)?|ролик(?:а|ов)?|"
        r"порци(?:я|й|и)?)\b",
        name,
    )
    if match:
        return float(match.group(1)), "шт"

    return 1.0, "шт"


def calculate_comparison_price(price, amount, amount_unit):
    """Считает цену за 100 г / 100 мл / 1 шт."""
    if price == "" or not amount or amount <= 0:
        return "", ""

    if amount_unit == "г":
        return round(price * 100 / amount, 2), "100 г"
    if amount_unit == "кг":
        grams = amount * 1000
        return round(price * 100 / grams, 2), "100 г"
    if amount_unit == "мл":
        return round(price * 100 / amount, 2), "100 мл"
    if amount_unit == "л":
        milliliters = amount * 1000
        return round(price * 100 / milliliters, 2), "100 мл"
    if amount_unit == "пакетик":
        return round(price / amount, 2), "1 пакетик"
    return round(price / amount, 2), "1 шт"


# ==========================================
# 6. ФОРМИРОВАНИЕ СТРОКИ ТОВАРА
# ==========================================

def format_number(value):
    if value is None:
        return ""
    value = float(value)
    if value.is_integer():
        return int(value)
    return round(value, 4)


def get_product_image(item):
    for image in item.get("gallery") or []:
        if image.get("type") == "IMAGE" and image.get("url"):
            return image.get("url")
    return item.get("imageUrl") or item.get("image") or ""


def get_price_and_quantity(item):
    """
    Возвращает (price, price_type, quantity, quantity_unit).

    Цены API приходят в копейках. Для весовых товаров на карточке
    показывается цена за шаг/фасовку (weighted.shelfLabel), поэтому
    фиксируем её как цену товара, а за 100 г пересчитываем отдельно.
    """
    raw_price = item.get("price")
    if raw_price is None:
        return "", "", 1, "шт"

    price = round(float(raw_price) / 100, 2)
    weighted = item.get("weighted") or {}

    if weighted.get("isWeighted"):
        shelf_label = (weighted.get("shelfLabel") or "").strip()
        amount, amount_unit = (None, None)
        if shelf_label:
            parsed_amount, parsed_unit = get_product_amount(
                shelf_label
            )
            # Если в метке нет единицы измерения, это не размер.
            if parsed_unit != "шт" or re.search(
                r"\d+\s*(?:шт|штук)", normalize_text(shelf_label)
            ):
                amount, amount_unit = parsed_amount, parsed_unit

        shelf_weight = weighted.get("shelfWeight")
        if not amount and shelf_weight:
            amount, amount_unit = float(shelf_weight), "г"

        if not amount:
            amount, amount_unit = 1.0, "шт"

        price_type = (
            f"₽/{shelf_label}" if shelf_label else "₽/шт"
        )
        return (
            price,
            price_type,
            format_number(amount),
            amount_unit,
        )

    amount, amount_unit = get_product_amount(
        item.get("name") or ""
    )
    return price, "₽/шт", format_number(amount), amount_unit


def build_rows(leaf_items, ordered_leaves):
    """
    Собирает уникальные товары, выбирая для каждого наиболее подходящий
    лист категории (см. leaf_priority), и превращает их в строки CSV.
    """
    products = {}

    for leaf in ordered_leaves:
        for item in leaf_items.get(leaf["id"], []):
            product_id = str(
                item.get("id") or item.get("productId") or ""
            )
            if not product_id or product_id in products:
                continue
            products[product_id] = (leaf, item)

    rows = []
    for product_id, (leaf, item) in products.items():
        name = (item.get("name") or "").strip()
        (
            price,
            price_type,
            quantity,
            quantity_unit,
        ) = get_price_and_quantity(item)

        amount = (
            float(quantity)
            if quantity not in ("", None)
            else None
        )
        price_per_unit, comparison_unit = (
            calculate_comparison_price(
                price, amount, quantity_unit
            )
        )

        rows.append(
            {
                "product": name,
                "category": leaf["root_name"],
                "subcategory": leaf["name"],
                "category_id": leaf["id"],
                "price": price,
                "price_type": price_type,
                "quantity": quantity,
                "quantity_unit": quantity_unit,
                "price_per_unit": price_per_unit,
                "comparison_unit": comparison_unit,
                "image": get_product_image(item),
                "product_id": product_id,
            }
        )

    rows.sort(
        key=lambda row: (
            row["category"],
            row["subcategory"],
            row["product"],
            str(row["product_id"]),
        )
    )
    return rows


# ==========================================
# 7. MAIN
# ==========================================

def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description=(
            "Парсер каталога магазина Магнит "
            "(Архангельск, ул. Урицкого, д. 50 к. 1)"
        )
    )
    parser.add_argument(
        "--output",
        default=str(
            script_dir / "magnit_products_uritskogo50.csv"
        ),
        help="Путь к итоговому CSV",
    )
    parser.add_argument(
        "--cache-dir",
        default=None,
        help="Папка для кэша категорий (необязательно)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=DEFAULT_WORKERS,
        help="Количество потоков",
    )
    parser.add_argument(
        "--mode",
        choices=sorted(MODES),
        default="offline",
        help=(
            "Режим каталога: offline — «В магазине» (по умолчанию), "
            "delivery — доставка, pickup — самовывоз"
        ),
    )
    parser.add_argument(
        "--store-code",
        default=None,
        help=(
            "Код магазина, если нужно указать вручную "
            "(по умолчанию ищется по адресу Урицкого 50, Архангельск)"
        ),
    )
    args = parser.parse_args()

    mode = MODES[args.mode]

    print("Поиск магазина по адресу...", flush=True)
    store = resolve_target_store(args.store_code)
    store_code = (store.get("externalId") or {}).get("storeCode")
    address = store.get("address") or ""
    coords = store.get("coordinates") or {}
    print(
        f"Магазин: {store_code} — {address} "
        f"({coords.get('latitude')}, {coords.get('longitude')})",
        flush=True,
    )
    print(
        f"Режим каталога: {mode['title']} "
        f"(storetype={mode['store_type']}, "
        f"catalogtype={mode['catalog_type']})",
        flush=True,
    )

    print("Загрузка дерева категорий...", flush=True)
    tree = fetch_category_tree(store_code, mode)
    leaves = collect_leaves(tree)
    print(
        f"Разделов верхнего уровня: {len(tree)}, "
        f"листовых категорий: {len(leaves)}",
        flush=True,
    )

    leaf_items, errors = crawl_all_leaves(
        leaves,
        store_code,
        args.mode,
        mode,
        cache_dir=args.cache_dir,
        workers=args.workers,
    )

    ordered_leaves = sorted(leaves, key=leaf_priority)
    rows = build_rows(leaf_items, ordered_leaves)
    print(f"Уникальных товаров: {len(rows)}", flush=True)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(
        output_path,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Готово! Записано товаров: {len(rows)}", flush=True)
    print(f"Файл: {output_path}", flush=True)
    if errors:
        print(
            f"Внимание: не удалось загрузить категорий: {len(errors)} "
            "(подробности выше).",
            flush=True,
        )


if __name__ == "__main__":
    main()
