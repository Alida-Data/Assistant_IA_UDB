import requests
from bs4 import BeautifulSoup
from pathlib import Path
import json
from urllib.parse import urljoin
import os

class UDBScraper:
    def __init__(self):
        self.base_url = "https://udb-sn.com/"
        self.headers = {"User-Agent": "Mozilla/5.0"}
        self.visited_links = set()
        self.internal_links = set()
        self.texts = set()

        # --- LOGIQUE DE CHEMIN ROBUSTE ---
        # On essaie d'abord de voir si on est dans Docker (Airflow)
        # Sinon, on utilise le chemin relatif par défaut
        if os.path.exists("/opt/airflow"):
            self.data_dir = Path("/opt/airflow/data")
        else:
            # Sur Windows, on crée un dossier data là où on lance le script
            self.data_dir = Path("./data")
            
        self.output_file = self.data_dir / "raw_udb.json"

    def prepare_folder(self):
        try:
            self.data_dir.mkdir(exist_ok=True, parents=True)
            print(f"Dossier de sortie : {self.data_dir.absolute()}")
        except Exception as e:
            print(f"Erreur création dossier : {e}")

    def fetch_page(self, url):
        try:
            response = requests.get(url, headers=self.headers, timeout=20)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Erreur sur {url} : {e}")
            return None

    def get_category(self, url):
        u = url.lower()
        if any(k in u for k in ["admission", "inscription"]): return "admission"
        if any(k in u for k in ["formation", "licence", "master"]): return "formation"
        if "contact" in u: return "contact"
        if "presentation" in u: return "presentation"
        return "general"

    def extract_text(self, html, url):
        try:
            soup = BeautifulSoup(html, "html.parser")
            category = self.get_category(url)
            for s in soup(["script", "style", "nav", "footer", "header"]):
                s.decompose()

            for tag in soup.find_all(["p", "h1", "h2", "h3", "li"]):
                text = tag.get_text(separator=" ", strip=True)
                if text and len(text) > 40:
                    obj = {"text": text, "source": url, "category": category}
                    self.texts.add(json.dumps(obj, ensure_ascii=False))
        except Exception as e:
            print(f"Erreur extraction : {e}")

    def run(self, max_pages=50):
        print("Démarrage du scraping...")
        self.prepare_folder()
        self.internal_links.add(self.base_url)

        while self.internal_links and len(self.visited_links) < max_pages:
            url = self.internal_links.pop()
            if url in self.visited_links: continue

            html = self.fetch_page(url)
            if html:
                self.extract_text(html, url)
                soup = BeautifulSoup(html, "html.parser")
                for a in soup.find_all("a", href=True):
                    link = urljoin(url, a["href"])
                    if "udb-sn.com" in link and link not in self.visited_links:
                        self.internal_links.add(link)
            self.visited_links.add(url)

        final_list = [json.loads(t) for t in self.texts]
        with open(self.output_file, "w", encoding="utf-8") as f:
            json.dump(final_list, f, ensure_ascii=False, indent=2)

        print(f"\n--- TERMINE : {len(final_list)} blocs dans {self.output_file} ---")

if __name__ == "__main__":
    scraper = UDBScraper()
    scraper.run()