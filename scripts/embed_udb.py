import psycopg2
from pgvector.psycopg2 import register_vector
from sentence_transformers import SentenceTransformer
import numpy as np

def generate_and_load_embeddings():
    # 1. Configuration du modèle
    print("Chargement du modèle d'IA (MiniLM-L12)...")
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

    # 2. Connexion à la base de données
    conn = psycopg2.connect(
        host="localhost",
        database="airflow",
        user="airflow",
        password="airflow",
        port="5433"
    )
    register_vector(conn)
    cur = conn.cursor()

    try:
        # 3. Récupération des données nettoyées
        print("Lecture des données de clean_udb...")
        cur.execute("SELECT content FROM clean_udb;")
        rows = cur.fetchall()

        if not rows:
            print(" La table clean_udb est vide.")
            return

        # Vidage de la table avant insertion
        cur.execute("TRUNCATE TABLE udb_embeddings RESTART IDENTITY;")

        # 4. Transformation et Insertion avec la source
        source_url = "https://udb-sn.com"
        print(f"Vectorisation et ajout de la source pour {len(rows)} blocs...")

        for row in rows:
            content = row[0]
            embedding = model.encode(content)

            # Insertion dans udb_embeddings (on ajoute 'source')
            cur.execute(
                """
                INSERT INTO udb_embeddings (content, embedding, source) 
                VALUES (%s, %s, %s)
                """,
                (content, embedding.tolist(), source_url)
            )

        conn.commit()
        print(f" Terminé ! 22 blocs insérés avec la source : {source_url}")

    except Exception as e:
        print(f" Erreur : {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    generate_and_load_embeddings()