import psycopg2
from sentence_transformers import SentenceTransformer

# Connexion à ragdb
conn = psycopg2.connect(
    host="postgres",
    port=5432,          # Vérifie le port exposé de ton docker-compose
    database="ragdb",
    user="airflow",
    password="airflow"
)
cur = conn.cursor()

# Exemple embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")

texts = ["Premier texte", "Deuxième texte", "Troisième texte"]
embeddings = model.encode(texts)

# Insertion
for text, emb in zip(texts, embeddings):
    cur.execute(
        "INSERT INTO documents (content, embedding) VALUES (%s, %s);",
        (text, emb.tolist())
    )

conn.commit()
cur.close()
conn.close()