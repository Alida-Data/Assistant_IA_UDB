import time
import os
import psycopg2
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import urlparse

load_dotenv()

# ---------------------------
# Connexion PostgreSQL
# ---------------------------
conn = psycopg2.connect(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=os.getenv("POSTGRES_PORT", "5432"),
    dbname=os.getenv("POSTGRES_DB", "airflow"),
    user=os.getenv("POSTGRES_USER", "airflow"),
    password=os.getenv("POSTGRES_PASSWORD", "airflow"),
)

cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS udb_content (
        id SERIAL PRIMARY KEY,
        content TEXT
    );
""")

# ---------------------------
# Configuration Selenium
# ---------------------------
chrome_options = Options()
chrome_options.add_argument("--headless")  # mode sans interface
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=chrome_options
)

# ---------------------------
# URL de base
# ---------------------------
base_url = "https://www.udb.sn/"
driver.get(base_url)
time.sleep(5)

# ---------------------------
# Récupérer tous les liens internes
# ---------------------------
links_elements = driver.find_elements(By.TAG_NAME, "a")
all_links = [a.get_attribute("href") for a in links_elements if a.get_attribute("href")]

# Filtrer pour ne garder que les liens vers udb.sn
internal_links = set()
for link in all_links:
    parsed = urlparse(link)
    if parsed.netloc.endswith("udb.sn"):
        internal_links.add(link)

# Ajouter la page d'accueil
internal_links.add(base_url)

print(f"{len(internal_links)} liens internes trouvés")

# ---------------------------
# Extraction des paragraphes sur chaque page
# ---------------------------
all_texts = set()

for link in internal_links:
    try:
        driver.get(link)
        time.sleep(3)  # attendre le JS
        paragraphs = driver.find_elements(By.TAG_NAME, "p")
        for p in paragraphs:
            text = p.text.strip()
            if len(text) > 40:  # filtre pour les textes significatifs
                all_texts.add(text)
    except Exception as e:
        print(f"Erreur sur {link}: {e}")

print(f"{len(all_texts)} paragraphes extraits au total")

# ---------------------------
# Insertion en base
# ---------------------------
cur.execute("TRUNCATE TABLE udb_content;")

for text in all_texts:
    cur.execute(
        "INSERT INTO udb_content (content) VALUES (%s);",
        (text,)
    )

conn.commit()
cur.close()
conn.close()
driver.quit()

print("Données insérées avec succès")
