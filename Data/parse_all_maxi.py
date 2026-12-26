# -*- coding: utf-8 -*-
"""
Парсер всего каталога Макси (Архангельск).

Собирает все уникальные товары из всех категорий каталога и сохраняет CSV
с теми же колонками, что и maxi_products_test2.csv:

    product, category, subcategory, category_id, price, price_type,
    quantity, quantity_unit, price_per_unit, comparison_unit, image

Данные о товарах и ценах берутся из API maxi.today:
  - /v4/delivery-web/product/list
  - /v5/delivery/product/get (для товаров на развес: цена за 100 г / за кг)
  - /v1/delivery-web/category/breadcrumps (названия категорий)
  - /v4/delivery-web/category/tree

Запуск:
    py parse_all_maxi.py
    py parse_all_maxi.py --output maxi_products_all.csv --cache-dir .maxi_cache
"""

import argparse
import csv
import html
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests


# ==========================================
# 1. НАСТРОЙКИ
# ==========================================

BASE_URL = "https://maxi-retail.ru"
API_BASE = "https://maxi.today/api"
CITY = "arhangelsk"

TREE_URL = f"{API_BASE}/v4/delivery-web/category/tree"
SITEMAP_URL = f"{BASE_URL}/site-map/{CITY}_sitemap.xml"
PRODUCT_LIST_URL = f"{API_BASE}/v4/delivery-web/product/list"
PRODUCT_GET_URL = f"{API_BASE}/v5/delivery/product/get"
BREADCRUMPS_URL = f"{API_BASE}/v1/delivery-web/category/breadcrumps"

PAGE_SIZE = 24  # именно 24: при page_size=100 API теряет часть товаров
REQUEST_TIMEOUT = 30
DEFAULT_WORKERS = 4

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/154.0.0.0 Safari/537.36"
)

API_HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "ApplicationVersion": "26.23.0",
    "PlatformName": "WEB",
    "CityCode": CITY,
    "Origin": BASE_URL,
    "Referer": BASE_URL + "/",
    "User-Agent": USER_AGENT,
}

HTML_HEADERS = {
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
]

_thread_local = threading.local()


def get_session():
    """Отдельная requests.Session на каждый поток."""
    if not hasattr(_thread_local, "session"):
        session = requests.Session()
        session.headers.update(API_HEADERS)
        _thread_local.session = session
    return _thread_local.session


def api_get(url, params, tries=10):
    """GET к API с ретраями и экспоненциальной паузой."""
    last_error = None
    for attempt in range(tries):
        rate_limited = False
        try:
            response = get_session().get(
                url,
                params=params,
                timeout=REQUEST_TIMEOUT,
            )
            if response.status_code == 429:
                rate_limited = True
            if response.status_code == 200:
                data = response.json()
                if data.get("errorCode") == 0:
                    return data
                last_error = (
                    f"API error: {data.get('errorMessage')}"
                )
            else:
                last_error = f"HTTP {response.status_code}"
        except Exception as error:  # сеть, JSON, таймаут и т.п.
            last_error = repr(error)

        if attempt < tries - 1:
            delay = min(0.5 * (2 ** attempt), 8)
            if rate_limited:
                delay = max(delay, min(2.0 * (attempt + 1), 20))
            time.sleep(delay + random.random() * 0.3)

    raise RuntimeError(f"Не удалось получить {url}: {last_error}")


# ==========================================
# 2. СБОР СПИСКА КАТЕГОРИЙ
# ==========================================

def collect_category_ids():
    """Возвращает множество ID категорий из дерева, sitemap и главной."""
    category_ids = set()
    tree_names = {}

    # 1) Дерево категорий (верхние уровни)
    tree_data = api_get(TREE_URL, {"city_code": CITY})
    tree = tree_data.get("response") or []

    def walk_tree(nodes):
        for node in nodes or []:
            cid = node.get("id")
            if cid is not None:
                cid = int(cid)
                category_ids.add(cid)
                tree_names[cid] = (node.get("name") or "").strip()
            walk_tree(node.get("childs") or [])

    walk_tree(tree)

    # 2) Sitemap: страницы категорий и категории из ссылок на товары
    try:
        response = requests.get(
            SITEMAP_URL,
            headers=HTML_HEADERS,
            timeout=60,
        )
        response.raise_for_status()
        pattern = re.compile(
            rf"^/{CITY}/catalog/(\d+)(?:/(\d+))?/?$"
        )
        for loc in re.findall(r"<loc>(.*?)</loc>", response.text):
            path = urlparse(loc).path
            match = pattern.match(path)
            if match:
                category_ids.add(int(match.group(1)))
    except Exception as error:
        print("Предупреждение: не удалось прочитать sitemap:", error)

    # 3) Ссылки на категории с главной страницы и из каталога
    html_pattern = re.compile(rf"/{CITY}/catalog/(\d+)")
    for url in (f"{BASE_URL}/{CITY}", f"{BASE_URL}/{CITY}/catalog"):
        try:
            response = requests.get(
                url,
                headers=HTML_HEADERS,
                timeout=40,
            )
            if response.status_code == 200:
                for cid in html_pattern.findall(response.text):
                    category_ids.add(int(cid))
        except Exception as error:
            print(
                f"Предупреждение: не удалось прочитать {url}: {error}"
            )

    return category_ids, tree_names


# ==========================================
# 3. ЗАГРУЗКА ТОВАРОВ КАТЕГОРИЙ
# ==========================================

def cache_file_path(cache_dir, category_id):
    if not cache_dir:
        return None
    return Path(cache_dir) / f"cat_{category_id}.json"


def load_category_cache(cache_dir, category_id):
    path = cache_file_path(cache_dir, category_id)
    if not path or not path.exists():
        return None

    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        if (
            data.get("complete")
            and str(data.get("id")) == str(category_id)
            and isinstance(data.get("items"), list)
        ):
            return data["items"]
    except Exception:
        pass
    return None


def save_category_cache(cache_dir, category_id, items, pages):
    path = cache_file_path(cache_dir, category_id)
    if not path:
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = str(path) + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(
            {
                "id": category_id,
                "complete": True,
                "pages": pages,
                "items": items,
            },
            file,
            ensure_ascii=False,
        )
    os.replace(temp_path, path)


def fetch_category_products(category_id, cache_dir=None):
    """Загружает все товары одной категории через API product/list."""
    cached = load_category_cache(cache_dir, category_id)
    if cached is not None:
        return cached

    items = []
    seen = set()
    page = 1

    while True:
        data = api_get(
            PRODUCT_LIST_URL,
            {
                "filter_offer": "false",
                "sort": "POPULAR",
                "page_number": page,
                "page_size": PAGE_SIZE,
                "city_code": CITY,
                "q": "",
                "category_id": category_id,
            },
        )
        products = data.get("response")

        if not isinstance(products, list) or not products:
            break

        new_count = 0
        for item in products:
            product_id = str(item.get("id", ""))
            if not product_id or product_id in seen:
                continue
            seen.add(product_id)
            new_count += 1
            items.append(
                {
                    "id": product_id,
                    "name": item.get("name"),
                    "price": item.get("price"),
                    "old_price": item.get("old_price"),
                    "disable": item.get("disable"),
                    "with_delivery": item.get("with_delivery"),
                    "only_online": item.get("only_online"),
                    "category_id": item.get("category_id"),
                    "image_url": item.get("image_url"),
                    "unit_type": item.get("unit_type"),
                }
            )

        if len(products) < PAGE_SIZE or new_count == 0:
            break
        page += 1
        if page > 1000:
            break

    save_category_cache(cache_dir, category_id, items, page)
    return items


def crawl_all_categories(category_ids, cache_dir=None, workers=DEFAULT_WORKERS):
    """Обходит категории и добавляет новые ID категорий из товаров."""
    pending = sorted(category_ids)
    known = set(pending)
    category_items = {}
    total_entries = 0
    started = time.time()
    processed = 0

    while pending:
        batch = pending
        pending = []

        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(
                    fetch_category_products, cid, cache_dir
                ): cid
                for cid in batch
            }
            for future in as_completed(futures):
                cid = futures[future]
                try:
                    items = future.result()
                except Exception as error:
                    print(
                        f"Ошибка категории {cid}: {error}",
                        flush=True,
                    )
                    items = []
                category_items[cid] = items
                total_entries += len(items)
                processed += 1

                if processed % 25 == 0 or processed % len(
                    known
                ) == 0:
                    print(
                        f"Категорий обработано: {processed} "
                        f"(в очереди: {len(known) - processed}), "
                        f"позиций: {total_entries}, "
                        f"{time.time() - started:.0f} с",
                        flush=True,
                    )

        new_categories = set()
        for items in category_items.values():
            for item in items:
                cid = item.get("category_id")
                if cid is None:
                    continue
                cid = int(cid)
                if cid not in known:
                    known.add(cid)
                    new_categories.add(cid)

        pending = sorted(new_categories)

    print(
        f"Готово: категорий {len(category_items)}, "
        f"позиций в категориях {total_entries}, "
        f"уникальных товаров "
        f"{len({str(i['id']) for items in category_items.values() for i in items})}",
        flush=True,
    )
    return category_items


# ==========================================
# 4. ДОПОЛНИТЕЛЬНЫЕ ДАННЫЕ ПО ТОВАРАМ
# ==========================================

def fetch_fraction_info(product_id):
    """Для весовых товаров уточняет цену за 100 г (fractionPrice)."""
    try:
        data = api_get(
            PRODUCT_GET_URL,
            {
                "uk": product_id,
                "delivery_able": "true",
                "city_code": CITY,
            },
        )
        response = data.get("response") or {}
        return (
            product_id,
            response.get("fractionPrice"),
            response.get("fractionUnitType"),
        )
    except Exception as error:
        print(
            f"Предупреждение: не удалось получить товар "
            f"{product_id}: {error}",
            flush=True,
        )
        return product_id, None, None


def fetch_category_name_from_html(category_id):
    """Резервный способ получить название категории из HTML."""
    try:
        response = requests.get(
            f"{BASE_URL}/{CITY}/catalog/{category_id}",
            headers=HTML_HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        match = re.search(
            r"<title>(.*?)</title>",
            response.text,
            re.S | re.I,
        )
        if match:
            title = html.unescape(match.group(1))
            title = re.sub(
                r"\s+купить с доставкой.*$",
                "",
                title,
                flags=re.I | re.S,
            )
            return title.strip()
    except Exception:
        pass
    return ""


def fetch_breadcrumbs(category_id):
    """Возвращает цепочку категорий: root -> ... -> leaf."""
    try:
        data = api_get(
            BREADCRUMPS_URL,
            {
                "city_code": CITY,
                "category_id": category_id,
            },
        )
        node = data.get("response")
        chain = []
        while isinstance(node, dict):
            chain.append(
                {
                    "id": node.get("id"),
                    "name": (node.get("name") or "").strip(),
                }
            )
            node = node.get("subitem")
        return category_id, chain
    except Exception as error:
        print(
            f"Предупреждение: не удалось получить категорию "
            f"{category_id}: {error}",
            flush=True,
        )
        fallback_name = fetch_category_name_from_html(category_id)
        if fallback_name:
            return category_id, [
                {"id": category_id, "name": fallback_name}
            ]
        return category_id, []


# ==========================================
# 5. РАСЧЁТ КОЛИЧЕСТВА И ЦЕНЫ ЗА ЕДИНИЦУ
#    (логика совпадает с test2.py)
# ==========================================

def get_product_amount(product_name):
    name = product_name.lower().replace(",", ".")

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

    # Объем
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

    # Пакетики
    match = re.search(
        r"(\d+)\s*"
        r"(?:пакетик(?:а|ов)?|фильтр[- ]пакет(?:а|ов)?)",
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

    # Другие варианты количества
    match = re.search(
        r"(\d+)\s*"
        r"(?:диск(?:а|ов)?|капсул(?:а|ы)?|"
        r"таблет(?:ка|ки|ок)|салфет(?:ка|ки|ок))",
        name,
    )
    if match:
        return float(match.group(1)), "шт"

    return 1, "шт"


def calculate_comparison_price(price, price_type, product_name):
    if price == "":
        return "", ""

    unit_lower = price_type.lower()
    amount, amount_unit = get_product_amount(product_name)

    # Цена за 100 г
    if "100" in unit_lower and ("г" in unit_lower or "гр" in unit_lower):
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
                return round(price * 100 / milliliters, 2), "100 мл"

        # Пакетики
        elif amount_unit == "пакетик":
            if amount > 0:
                return round(price / amount, 2), "1 пакетик"

        # Штучные товары
        else:
            if amount > 0:
                return round(price / amount, 2), "1 шт"

    return round(price, 2), "1 шт"


# ==========================================
# 6. ФОРМИРОВАНИЕ СТРОКИ ТОВАРА
# ==========================================

def resolve_price(item, fraction_info):
    """
    Возвращает (price в рублях, price_type) как на карточке товара.
    Цены API приходят в копейках.
    """
    price_kopecks = item.get("price")
    if price_kopecks is None:
        return "", ""

    unit_type = (item.get("unit_type") or "").strip()
    fraction_price, fraction_unit_type = fraction_info

    if unit_type == "кг" and fraction_price is not None:
        price = round(float(fraction_price) / 100, 2)
        unit_label = (fraction_unit_type or "100 г").strip()
        return price, f"₽/{unit_label}"

    price = round(float(price_kopecks) / 100, 2)
    if unit_type:
        return price, f"₽/{unit_type}"
    return price, ""


def build_category_lookup(category_ids, breadcrumbs, tree_names):
    """Возвращает словарь category_id -> (category, subcategory)."""
    lookup = {}
    for cid in category_ids:
        chain = breadcrumbs.get(cid) or []
        if chain:
            root_name = chain[0]["name"]
            leaf_name = chain[-1]["name"]
            lookup[cid] = (root_name, leaf_name)
        else:
            name = tree_names.get(cid, "")
            lookup[cid] = (name, name)
    return lookup


def build_rows(products, fraction_data, category_lookup):
    rows = []
    for product_id, item in products.items():
        product_name = (item.get("name") or "").strip()
        raw_category_id = item.get("category_id")
        category_id = (
            str(raw_category_id)
            if raw_category_id is not None
            else ""
        )

        category, subcategory = ("", "")
        if raw_category_id is not None:
            category, subcategory = category_lookup.get(
                int(raw_category_id), ("", "")
            )

        fraction_info = fraction_data.get(
            product_id, (None, None)
        )
        price, price_type = resolve_price(item, fraction_info)

        amount, amount_unit = get_product_amount(product_name)
        price_per_unit, comparison_unit = calculate_comparison_price(
            price,
            price_type,
            product_name,
        )

        rows.append(
            {
                "product": product_name,
                "category": category,
                "subcategory": subcategory,
                "category_id": category_id,
                "price": price,
                "price_type": price_type,
                "quantity": amount,
                "quantity_unit": amount_unit,
                "price_per_unit": price_per_unit,
                "comparison_unit": comparison_unit,
                "image": item.get("image_url") or "",
            }
        )

    rows.sort(
        key=lambda row: (
            row["category"],
            row["subcategory"],
            row["product"],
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
        description="Парсер всего каталога Макси в CSV"
    )
    parser.add_argument(
        "--output",
        default=str(script_dir / "maxi_products_all.csv"),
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
    args = parser.parse_args()

    print("Сбор списка категорий...", flush=True)
    category_ids, tree_names = collect_category_ids()
    print(f"Найдено категорий: {len(category_ids)}", flush=True)

    category_items = crawl_all_categories(
        category_ids,
        cache_dir=args.cache_dir,
        workers=args.workers,
    )

    # Уникальные товары по ID
    products = {}
    for items in category_items.values():
        for item in items:
            product_id = str(item.get("id"))
            if product_id and product_id not in products:
                products[product_id] = item

    print(f"Уникальных товаров: {len(products)}", flush=True)

    # Для товаров на развес уточняем цену за 100 г
    kg_ids = [
        pid
        for pid, item in products.items()
        if (item.get("unit_type") or "").strip() == "кг"
    ]
    print(
        f"Уточнение цены для весовых товаров: {len(kg_ids)}...",
        flush=True,
    )
    fraction_data = {}
    if kg_ids:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = [
                executor.submit(fetch_fraction_info, pid)
                for pid in kg_ids
            ]
            for future in as_completed(futures):
                pid, fraction_price, fraction_unit = future.result()
                fraction_data[pid] = (
                    fraction_price,
                    fraction_unit,
                )
    for pid in products:
        fraction_data.setdefault(pid, (None, None))

    # Названия и иерархия категорий товаров
    product_category_ids = sorted(
        {
            int(item.get("category_id"))
            for item in products.values()
            if item.get("category_id") is not None
        }
    )
    print(
        f"Загрузка названий категорий: "
        f"{len(product_category_ids)}...",
        flush=True,
    )
    breadcrumbs = {}
    if product_category_ids:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = [
                executor.submit(fetch_breadcrumbs, cid)
                for cid in product_category_ids
            ]
            for future in as_completed(futures):
                cid, chain = future.result()
                breadcrumbs[cid] = chain

    category_lookup = build_category_lookup(
        product_category_ids,
        breadcrumbs,
        tree_names,
    )
    rows = build_rows(products, fraction_data, category_lookup)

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


if __name__ == "__main__":
    main()
