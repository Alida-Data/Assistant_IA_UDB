import psycopg2
import json
from pathlib import Path

# Configuration des chemins pour Docker
DATA_DIR = Path("/opt/airflow/data")
raw_file = DATA_DIR / "raw_udb.json"
clean_file = DATA_DIR / "clean_udb.json"

def run_load():
    conn = None
    try:
        # Connexion à PostgreSQL
        conn = psycopg2.connect(
            host="postgres",
            port="5432",
            dbname="airflow",
            user="airflow",
            password="airflow"
        )
        cur = conn.cursor()

        # 1. Création des tables si elles n'existent pas
        cur.execute("""
        CREATE TABLE IF NOT EXISTS raw_udb (
            id SERIAL PRIMARY KEY,
            content TEXT
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS clean_udb (
            id SERIAL PRIMARY KEY,
            content TEXT
        )
        """)

        # 2. NETTOYAGE DES TABLES (Évite les doublons à chaque run)
        print(" Nettoyage des tables existantes...")
        cur.execute("TRUNCATE TABLE raw_udb, clean_udb RESTART IDENTITY;")

        # 3. Chargement des données brutes (raw)
        if raw_file.exists():
            with open(raw_file, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
            for text in raw_data:
                cur.execute("INSERT INTO raw_udb (content) VALUES (%s)", (text,))
            print(f" {len(raw_data)} lignes insérées dans raw_udb")
        else:
            print(f" Fichier {raw_file} introuvable.")

        # 4. Chargement des données nettoyées (clean)
        if clean_file.exists():
            with open(clean_file, "r", encoding="utf-8") as f:
                clean_data = json.load(f)
            for text in clean_data:
                cur.execute("INSERT INTO clean_udb (content) VALUES (%s)", (text,))
            print(f" {len(clean_data)} lignes insérées dans clean_udb")
        else:
            print(f" Fichier {clean_file} introuvable.")

        # Validation finale
        conn.commit()
        cur.close()
        print(" Données chargées avec succès dans PostgreSQL !")

    except Exception as e:
        print(f" Erreur lors du chargement : {e}")
        if conn:
            conn.rollback()
        raise e # On remonte l'erreur pour l'orchestrateur
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    run_load()