import psycopg2

# Connexion à PostgreSQL (depuis Windows)
conn = psycopg2.connect(
    host="localhost",      # Windows -> conteneur exposé
    port=5433,             # 5433 car mappé dans docker-compose
    database="airflow",
    user="airflow",
    password="airflow"
)
cur = conn.cursor()

# Exemple d'embedding complet de 384 dimensions
query_emb = [0.1]*384
query_str = str(query_emb)  # transforme en '[0.1, 0.1, ..., 0.1]'

# Requête SQL pour récupérer les 20 plus proches
cur.execute(f"""
SELECT id, content
FROM udb_embeddings
ORDER BY embedding <-> '{query_str}'::vector
LIMIT 20;
""")

results = cur.fetchall()
for r in results:
    print(r)

cur.close()
conn.close()
