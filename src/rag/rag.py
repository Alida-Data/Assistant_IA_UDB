rag_service.py : import requests
from services.ollama_service import OllamaService
from services.vector_service import VectorService
from config import Config
 
class RAGService:
    def __init__(self):
        self.ollama = OllamaService()
        self.vector_db = VectorService()
 
    def _embed(self, text: str) -> list:
        response = requests.post(
            f"{Config.OLLAMA_URL}/api/embeddings",
            json={
                "model": Config.MODEL_NAME,
                "prompt": text
            }
        )
        return response.json()["embedding"]
 
    def ask(self, question: str) -> str:
        embedding = self._embed(question)
        contexts = self.vector_db.search(embedding)
 
        context_text = "\n".join(contexts)
 
        prompt = f"""
        Tu es un assistant expert.
        Utilise le contexte suivant pour répondre.
 
        Contexte:
        {context_text}
 
        Question:
        {question}
        """
