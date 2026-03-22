from pathlib import Path
import json
import re
import os

class UDBTransformer:
    def __init__(self):
        # Utilise le chemin Docker si présent, sinon le chemin local
        if os.path.exists("/opt/airflow"):
            self.data_dir = Path("/opt/airflow/data")
        else:
            self.data_dir = Path("./data")
            
        self.input_file = self.data_dir / "raw_udb.json"
        self.output_file = self.data_dir / "clean_udb.json"
        self.min_length = 40
        self.ignore_list = ["copyright", "javascript", "navigation", "style", "script"]

    def fix_glued_text(self, text):
        """Sépare les mots collés spécifiques au site UDB."""
        if not text: return ""

        # 1. Sépare les mois collés aux chiffres (ex: 17DEC -> 17 DEC)
        text = re.sub(r'(\d{1,2})([A-Z]{3})', r'\1 \2 ', text)

        # 2. Sépare les majuscules collées au texte (ex: DECCérémonie -> DEC Cérémonie)
        text = re.sub(r'([A-Z]{3})([A-Z][a-z])', r'\1 \2', text)

        # 3. Sépare les mentions UFR ou matières collées (ex: Juridiquel´UFR -> Juridique l´UFR)
        text = re.sub(r'([a-z])(l´UFR)', r'\1 \2', text, flags=re.IGNORECASE)
        text = re.sub(r'([a-z])(Les Diplômes)', r'\1 \2', text)

        # 4. Ajoute un espace entre minuscule et majuscule (ex: ContactVous -> Contact Vous)
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        
        # 5. Ajoute un espace entre chiffre et lettre (ex: 2017Rentrée -> 2017 Rentrée)
        text = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', text)

        # 6. Nettoyage des retours à la ligne et caractères spéciaux
        text = text.replace('\r', ' ').replace('\n', ' ')
        text = text.replace("Tel:", " Tel: ").replace("Fax:", " Fax: ")

        return text

    def clean_text(self, text):
        """Nettoyage complet du texte."""
        if not text: return ""
        text = self.fix_glued_text(text)
        
        # Nettoyage des espaces multiples
        text = " ".join(text.split())
        
        # Nettoyage des caractères de bordure
        return text.strip("»«•- ")

    def is_valid(self, text, seen_set):
        """Vérifie l'utilité et l'unicité du bloc de texte."""
        if not text or len(text) < self.min_length or text in seen_set:
            return False
        if any(word in text.lower() for word in self.ignore_list):
            return False
        return True

    def run(self):
        try:
            print(f" Démarrage de la transformation...")
            if not self.input_file.exists():
                print(f" Erreur : Fichier source introuvable à {self.input_file}")
                return

            with open(self.input_file, "r", encoding="utf-8") as f:
                raw_data = json.load(f)

            clean_texts = []
            seen = set()

            # On traite chaque item (dictionnaire du scraper)
            for item in raw_data:
                # Extraction du texte selon le format (dict ou string)
                content = item.get("text", "") if isinstance(item, dict) else str(item)
                
                processed = self.clean_text(content)
                
                if self.is_valid(processed, seen):
                    clean_texts.append(processed)
                    seen.add(processed)

            # Sauvegarde du résultat
            with open(self.output_file, "w", encoding="utf-8") as f:
                json.dump(clean_texts, f, ensure_ascii=False, indent=2)

            print(f"✅ Nettoyage terminé : {len(clean_texts)} blocs sauvegardés dans {self.output_file}")

        except Exception as e:
            print(f" Erreur pendant la transformation : {e}")
            raise e

def run_transform():
    UDBTransformer().run()

if __name__ == "__main__":
    run_transform()