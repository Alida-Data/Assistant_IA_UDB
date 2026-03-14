import os

class Config:
    # URL Ollama
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
    MODEL_NAME = os.getenv("MODEL_NAME", "mistral")

    # PostgreSQL Docker interne
    DB_HOST = os.getenv("DB_HOST", "postgres")
    DB_NAME = os.getenv("DB_NAME", "ragdb")
    DB_USER = os.getenv("DB_USER", "airflow")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "airflow")
    DB_PORT = int(os.getenv("DB_PORT", 5432))  # converti en int