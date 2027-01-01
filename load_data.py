"""Creates the tables and loads the Olist CSV files into the olist database."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

# Parent tables first: orders needs customers, order_items needs orders.
FILES = {
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
}

with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
) as conn:
    conn.execute(Path("schema.sql").read_text())  # create the tables if they do not exist
    conn.execute("TRUNCATE " + ", ".join(FILES))  # empty the tables, so nothing loads twice

    for table, filename in FILES.items():
        with open(Path("data") / filename, encoding="utf-8-sig") as file:
            columns = file.readline().strip()  # the header row
            with conn.cursor().copy(f"COPY {table} ({columns}) FROM STDIN WITH (FORMAT csv)") as copy:
                while chunk := file.read(1_000_000):
                    copy.write(chunk)
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count:,} rows")
