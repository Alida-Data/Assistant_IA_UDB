# -*- coding: utf-8 -*-
import psycopg2
from pgvector.psycopg2 import register_vector
from sentence_transformers import SentenceTransformer
import numpy as np
import os

# Force l'encodage pour éviter les erreurs sur Windows
os.environ["PYTHONIOENCODING"] = "utf-8"

def generate_and_load_embeddings():
    # 1. Configuration du modèle (Le plus performant pour le français)
    print("--- Chargement du modèle d'IA (MiniLM-L12 Multilingue) ---")
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

    # 2. Connexion à la base de données (Configuration Airflow locale)
    try:
        conn = psycopg2.connect(
            host="127.0.0.1",
            database="airflow",
            user="airflow",
            password="airflow",
            port=5433
        )
        register_vector(conn)
        cur = conn.cursor()
        print(" Connexion à PostgreSQL réussie !")

        # 3. Récupération des données de la table SQL
        print(" Lecture des données de la table clean_udb...")
        cur.execute("SELECT content FROM clean_udb;")
        rows = cur.fetchall()
        
        # On transforme les résultats SQL en une liste simple
        data_list = [row[0] for row in rows]

        # 4. Ajout MANUEL des tarifs et infos clés (pour être sûr qu'ils y soient)
        print(" Ajout des tarifs et informations administratives...")
        tarifs_et_infos = [
            "Tarifs Licence (1, 2 et 3) : Inscription 40 000 F CFA, Scolarité 40 000 F CFA/mois pendant 9 mois.",
            "Tarifs Master I : Inscription 40 000 F CFA, Scolarité 50 000 F CFA/mois pendant 9 mois.",
            "Tarifs Master II : Inscription 100 000 F CFA, Scolarité 50 000 F CFA/mois pendant 9 mois.",
            "Les U.F.R de l'UDB : Génie Juridique, Génie Gestion Économique, Sciences et Technologies, Langues et Affaires.",
            "Contact UDB Dakar : 12, Avenue Bourguiba. Tel: +221 33 825 36 11, Email: info@udb-sn.com."
        ]
        
        # Fusion des données SQL et des données manuelles
        final_data = data_list + tarifs_et_infos

        if not final_data:
            print(" Aucune donnée à traiter.")
            return

        # 5. Nettoyage de la table de destination
        print(" Vidage de la table udb_embeddings...")
        cur.execute("TRUNCATE TABLE udb_embeddings RESTART IDENTITY;")

        # 6. Vectorisation et Insertion
        source_url = "https://udb-sn.com"
        print(f" Vectorisation en cours de {len(final_data)} blocs...")

        for i, content in enumerate(final_data):
            # Transformation du texte en vecteur (Embedding)
            embedding = model.encode(content)

            # Insertion dans la base
            cur.execute(
                """
                INSERT INTO udb_embeddings (content, embedding, source) 
                VALUES (%s, %s, %s)
                """,
                (content, embedding.tolist(), source_url)
            )
            if (i + 1) % 5 == 0:
                print(f"  > {i + 1} blocs traités...")

        conn.commit()
        print(f"\n✨ Bravo Alida ! {len(final_data)} blocs insérés avec succès.")
        print(" Ton assistant n8n est maintenant prêt à répondre sur les tarifs et l'UDB !")

    except Exception as e:
        print(f" Erreur : {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            cur.close()
            conn.close()

if __name__ == "__main__":
    generate_and_load_embeddings()