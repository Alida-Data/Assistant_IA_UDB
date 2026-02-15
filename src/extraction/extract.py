import requests
import os
from pathlib import Path

URL = "https://www.udb.sn/"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

#  Trouve automatiquement la racine du projet
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

def extract():

    DATA_DIR.mkdir(exist_ok=True)

    try:
        response = requests.get(URL, headers=HEADERS)

        if response.status_code == 200:

            with open(DATA_DIR / "raw_udb.html", "w", encoding="utf-8") as f:
                f.write(response.text)

            print(" Extraction réussie")

        else:
            print(f"❌ Erreur HTTP : {response.status_code}")

    except Exception as e:
        print(f"❌ Erreur : {e}")

if __name__ == "__main__":
    extract()
