import requests
from bs4 import BeautifulSoup
from pathlib import Path
import json
import os

# Configuration des chemins (Adapté pour Docker/Airflow)
DATA_DIR = Path("/opt/airflow/data")
OUTPUT_FILE = DATA_DIR / "raw_udb.json"

# URL cible
URL = "https://udb-sn.com/"

# Headers pour éviter d'être bloqué
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

def extract():
    # Crée automatiquement le dossier 'data' s'il n'existe pas
    DATA_DIR.mkdir(exist_ok=True, parents=True)

    texts = set() # Utilisation d'un set pour éviter les doublons de texte

    try:
        print(f"Scraping en cours : {URL}")
        response = requests.get(URL, headers=HEADERS, timeout=30)
        
        if response.status_code == 200:
            # Analyse du contenu HTML
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Extraction ciblée (Titres et Paragraphes)
            for tag in soup.find_all(["p", "h1", "h2", "h3", "article"]):
                text = tag.get_text(strip=True)
                # On ne garde que les phrases qui ont un minimum de contenu
                if len(text) > 0:
                    texts.add(text)
            
            # Sauvegarde au format JSON (plus propre que le HTML brut)
            unique_texts = list(texts)
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(unique_texts, f, ensure_ascii=False, indent=2)
            
            print(f"Extraction réussie : {len(unique_texts)} lignes sauvées dans {OUTPUT_FILE}")
        
        else:
            print(f"Erreur HTTP : {response.status_code}")

    except Exception as e:
        print(f" Une erreur est survenue : {e}")

if __name__ == "__main__":
    extract()