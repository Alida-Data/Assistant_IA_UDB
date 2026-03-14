# src/embeddings/generate_embeddings_udb.py

import os
import psycopg2
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

from nlp_cleaning import clean_text_nlp

load_dotenv()

# ---------------------------
# Connexion PostgreSQL
# ---------------------------
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": "postgres",
    "port": 5432,
    "database": "airflow",
    "user": "airflow",
    "password": "airflow",
}

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")



# ---------------------------
# Lecture des données UDB
# ---------------------------
cur.execute("""
    SELECT id, content
    FROM udb_content
    WHERE content IS NOT NULL;
""")

rows = cur.fetchall()
print(f" Textes chargés : {len(rows)}")

if not rows:
    print(" Aucun texte à vectoriser")
    exit()

ids = []
clean_texts = []

for _id, content in rows:
    cleaned = clean_text_nlp(content)

    if len(cleaned) < 20:
        continue

    ids.append(_id)
    clean_texts.append(cleaned)

print(f" Textes après nettoyage NLP : {len(clean_texts)}")

# ---------------------------
# Embeddings
# ---------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")

embeddings = model.encode(
    clean_texts,
    show_progress_bar=True
)

print(" Embeddings générés")

# ---------------------------
# Création table vectorielle
# ---------------------------
cur.execute("""
    CREATE TABLE IF NOT EXISTS udb_embeddings (
        id SERIAL PRIMARY KEY,
        content TEXT,
        embedding VECTOR(384)
    );
""")

# Optionnel : vider la table avant réinsertion
cur.execute("TRUNCATE TABLE udb_embeddings;")

# ---------------------------
# Insertion dans PostgreSQL (pgvector)
# ---------------------------
for text, emb in zip(clean_texts, embeddings):
    cur.execute(
        """
        INSERT INTO udb_embeddings (content, embedding)
        VALUES (%s, %s);
        """,
        (text, emb.tolist())
    )

conn.commit()
cur.close()
conn.close()

print(" Vectorisation UDB terminée et sauvegardée dans PostgreSQL")
