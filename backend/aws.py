import psycopg2
from pgvector.psycopg2 import register_vector
import ollama

# 1. Connexion à ta base AWS
conn = psycopg2.connect("host=13.39.8.176 dbname=udb user=alida password=alida")
register_vector(conn)
cur = conn.cursor()

# 2. Ta question
question = "Quels sont les tarifs pour le Master ?"

# 3. Génération du vecteur pour la question
response = ollama.embeddings(model='all-minilm', prompt=question) # Ou le modèle utilisé pour tes 384 dimensions
question_embedding = response['embedding']

# 4. Recherche de la réponse la plus proche sur AWS
cur.execute("SELECT content FROM udb_embeddings ORDER BY embedding <-> %s::vector LIMIT 1;", (question_embedding,))
answer = cur.fetchone()

print(f"Question: {question}")
print(f"Réponse trouvée sur AWS: {answer[0]}")

cur.close()
conn.close()