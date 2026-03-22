import psycopg2
from psycopg2.extras import execute_values
import json
from pathlib import Path
import os

class UDBLoader:
    def __init__(self):
        # Configuration des chemins intelligente (Docker vs Local)
        if os.path.exists("/opt/airflow"):
            self.data_dir = Path("/opt/airflow/data")
        else:
            self.data_dir = Path("./data")
            
        self.raw_file = self.data_dir / "raw_udb.json"
        self.clean_file = self.data_dir / "clean_udb.json"
        
        # Paramètres de connexion (Utilisation des variables Airflow par défaut)
        self.db_params = {
            "host": "postgres",
            "port": "5432",
            "dbname": "airflow",
            "user": "airflow",
            "password": "airflow"
        }

    def get_connection(self):
        """Crée et retourne une connexion à PostgreSQL."""
        return psycopg2.connect(**self.db_params)

    def create_tables(self, cursor):
        """Crée les tables si elles n'existent pas encore."""
        print(" Vérification des tables...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS raw_udb (
                id SERIAL PRIMARY KEY,
                content TEXT,
                source TEXT,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS clean_udb (
                id SERIAL PRIMARY KEY,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

    def truncate_tables(self, cursor):
        """Vide les tables avant un nouveau chargement."""
        print(" Nettoyage des tables (Truncate)...")
        cursor.execute("TRUNCATE TABLE raw_udb, clean_udb RESTART IDENTITY;")

    def upload_json(self, cursor, file_path, table_name):
        """Lit un fichier JSON et insère les données selon leur format."""
        if not file_path.exists():
            print(f"Fichier {file_path.name} introuvable, ignoré.")
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            if not data:
                print(f"ℹLe fichier {file_path.name} est vide.")
                return

            if table_name == "raw_udb":
                # Format dictionnaire du scraper : {'text':..., 'source':..., 'category':...}
                values = [(item.get("text"), item.get("source"), item.get("category")) for item in data]
                query = f"INSERT INTO {table_name} (content, source, category) VALUES %s"
            else:
                # Format liste de textes du transformer : ["texte1", "texte2"]
                values = [(str(text),) for text in data]
                query = f"INSERT INTO {table_name} (content) VALUES %s"

            execute_values(cursor, query, values)
            print(f" {len(data)} lignes chargées dans {table_name}")

        except (json.JSONDecodeError, IOError) as e:
            print(f" Erreur lors de la lecture de {file_path.name} : {e}")

    def run(self):
        """Exécute le pipeline complet de chargement."""
        conn = None
        try:
            print(" Démarrage du chargement PostgreSQL...")
            conn = self.get_connection()
            cur = conn.cursor()

            # Étapes du processus
            self.create_tables(cur)
            self.truncate_tables(cur)
            
            # Chargement des deux fichiers
            self.upload_json(cur, self.raw_file, "raw_udb")
            self.upload_json(cur, self.clean_file, "clean_udb")

            # Validation
            conn.commit()
            cur.close()
            print(" Chargement terminé avec succès !")

        except psycopg2.Error as e:
            print(f" Erreur de base de données : {e}")
            if conn:
                conn.rollback()
            raise e 
        
        except Exception as e:
            print(f" Erreur inattendue : {e}")
            if conn:
                conn.rollback()
            raise e
            
        finally:
            if conn:
                conn.close()
                print("🔌 Connexion PostgreSQL fermée.")

def run_load():
    loader = UDBLoader()
    loader.run()

if __name__ == "__main__":
    run_load()