import json
import psycopg2
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

def load_to_postgres():

    file_path = DATA_DIR / "clean_udb.json"

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    conn = None
    cursor = None

    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "postgres"),
            port=os.getenv("POSTGRES_PORT", "5432"),  # 
            database=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD")
        )

        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS udb_content (
                id SERIAL PRIMARY KEY,
                content TEXT
            );
        """)

        for text in data:
            cursor.execute(
                "INSERT INTO udb_content (content) VALUES (%s);",
                (text,)
            )

        conn.commit()
        print(" Données chargées dans PostgreSQL")

    except Exception as e:
        print(" Erreur :", e)

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

if __name__ == "__main__":
    load_to_postgres()
