import os
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

def run_query(sql, params=None):
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("READER_USER"),
        password=os.getenv("READER_PASSWORD"),
    ) as conn:
        cursor = conn.execute(sql, params)
        columns = [c.name for c in cursor.description]
        return pd.DataFrame(cursor.fetchall(), columns=columns)

if __name__ == "__main__":
    print(run_query("SELECT COUNT(*) AS total_orders FROM orders"))