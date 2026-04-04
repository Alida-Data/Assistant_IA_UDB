import os

class Config:
    # URL Ollama (interne au réseau Docker)
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
    MODEL_NAME = os.getenv("MODEL_NAME", "all-minilm")
    
    # PostgreSQL (interne au réseau Docker)
    DB_HOST = os.getenv("DB_HOST", "postgres")
    DB_NAME = os.getenv("DB_NAME", "airflow")
    DB_USER = os.getenv("DB_USER", "airflow")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "airflow")
    
    # Sécurité : On s'assure que le port est bien un entier
    try:
        DB_PORT = int(os.getenv("DB_PORT", 5432))
    except ValueError:
        DB_PORT = 5432