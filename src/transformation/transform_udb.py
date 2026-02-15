from bs4 import BeautifulSoup
from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

def transform():

    input_file = DATA_DIR / "raw_udb.html"
    output_file = DATA_DIR / "clean_udb.json"

    with open(input_file, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    # Exemple : récupérer tous les textes du site
    texts = []

    for tag in soup.find_all(["p", "h1", "h2", "h3", "li"]):
        text = tag.get_text(strip=True)
        if text:
            texts.append(text)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(texts, f, ensure_ascii=False, indent=2)

    print(" Transformation terminée")

if __name__ == "__main__":
    transform()
