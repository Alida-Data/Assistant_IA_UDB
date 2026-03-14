
from pathlib import Path
import json

# Chemin absolu pour Docker (recommandé) ou relatif via BASE_DIR
DATA_DIR = Path("/opt/airflow/data")

def run_transform(): # Renommé pour l'importation
    input_file = DATA_DIR / "raw_udb.json"
    output_file = DATA_DIR / "clean_udb.json"

    if not input_file.exists():
        print(f" Erreur : {input_file} introuvable. L'extraction a-t-elle réussi ?")
        return

    print(f"⚙️ Nettoyage des données depuis {input_file}...")
    
    with open(input_file, "r", encoding="utf-8") as f:
        texts = json.load(f)

    # Utilisation d'un set pour supprimer les doublons exacts lors de la transformation
    clean_texts = []
    seen = set()

    for text in texts:
        text = " ".join(text.split()) # Nettoie les espaces
        if len(text) > 40 and text not in seen:
            clean_texts.append(text)
            seen.add(text)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(clean_texts, f, ensure_ascii=False, indent=2)

    print(f"{len(clean_texts)} textes uniques et nettoyés sauvés dans {output_file}")

if __name__ == "__main__":
    run_transform()