
import pandas as pd

# Входной и выходной файлы
INPUT_FILE = "maxi_products.csv"
OUTPUT_FILE = "maxi_top_products.csv"

# Загружаем исходный CSV
df = pd.read_csv(INPUT_FILE)

# Преобразуем цену за единицу в число
df["price_per_unit"] = pd.to_numeric(
    df["price_per_unit"], errors="coerce"
)

# Убираем товары без категории или цены за единицу
df = df.dropna(subset=["category", "price_per_unit"])

# Сортируем товары по выгодности
df = df.sort_values("price_per_unit", ascending=True)

# Оставляем топ-3 товара в каждой категории
# Дополнительно учитываем единицу сравнения,
# чтобы не сравнивать, например, штуки и килограммы
top_products = (
    df.groupby(
        ["category", "comparison_unit"],
        group_keys=False
    )
    .head(3)
)

# Оставляем только необходимые столбцы
top_products = top_products[
    [
        "product",
        "price_per_unit",
        "price",
        "price_type",
        "category",
        "image"
    ]
]

# Сохраняем результат
top_products.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print(f"Готово! Сохранено {len(top_products)} товаров.")
print(f"Файл: {OUTPUT_FILE}")
