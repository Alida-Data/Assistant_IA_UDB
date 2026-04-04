def _embed(self, text: str) -> list:
    """
    Génère un embedding de 384 dimensions via Ollama.
    Utilise all-minilm pour correspondre à la table udb_embeddings.
    """
    try:
        response = requests.post(
            f"{Config.OLLAMA_URL}/api/embeddings",
            json={
                "model": "all-minilm", # Modèle forcé pour la dimension 384
                "prompt": text
            },
            timeout=10 # Évite que le script ne reste bloqué si Ollama est lent
        )
        
        # Vérifie si la requête a réussi (lève une erreur si 400 ou 500)
        response.raise_for_status() 
        
        data = response.json()
        
        if "embedding" in data:
            return data["embedding"]
        else:
            print("Erreur : Le format de réponse d'Ollama est incorrect.")
            return []

    except requests.exceptions.RequestException as e:
        # Capture les erreurs de connexion, timeout, ou mauvaises requêtes
        print(f"Erreur de connexion Ollama : {e}")
        return []
    except Exception as e:
        # Capture toute autre erreur imprévue
        print(f"Erreur inattendue lors de l'embedding : {e}")
        return []